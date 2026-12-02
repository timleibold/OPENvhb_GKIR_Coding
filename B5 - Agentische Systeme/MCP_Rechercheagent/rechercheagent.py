# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=2.3,<3", "openai>=1.40", "python-dotenv", "pandas>=3", "scikit-learn", "scipy"]
# ///
"""
Agentischer Rechercheagent: Das RAG aus Modul B3 wird zum Agenten.

Unterschied zum klassischen RAG (B3):
  RAG:    Frage -> 1x suchen -> Top-k Absätze in den Prompt -> Antwort
  Agent:  Frage -> LLM plant -> sucht, liest, folgt Zitaten, sucht erneut … (Schleife)
          -> Antwort -> automatische Belegprüfung -> ggf. Überarbeitung

Das LLM spricht dabei NICHT direkt mit dem Datensatz, sondern nur über die
MCP-Tools des Servers bverfge_mcp_server.py. Der Agent (= MCP-Client) weiß
nichts über Pandas, BM25 oder Pickle-Dateien – er entdeckt die Werkzeuge zur
Laufzeit über das Protokoll.

Aufruf:
    uv run --script rechercheagent.py "Gilt die Meinungsfreiheit auch zwischen Privaten?"

API-Key (in .env oder als Umgebungsvariable):
    OPENAI_API_KEY=...                         -> OpenAI (Standard)
    LLM_PROVIDER=gemini  + GEMINI_API_KEY=...  -> Gemini über die OpenAI-kompatible Schnittstelle
    AGENT_MODEL=...                            -> anderes Modell wählen
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

load_dotenv()

MAX_SCHRITTE = 15        # Sicherung gegen Endlosschleifen
MAX_UEBERARBEITUNGEN = 2  # wie oft der Agent nach fehlgeschlagener Belegprüfung nachbessern darf
MAX_TOOL_ZEICHEN = 8000   # Tool-Ergebnisse kürzen, damit das Kontextfenster nicht überläuft

SERVER = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).with_name("bverfge_mcp_server.py"))],
)

# Findet Zitate wie "BVerfGE 7, 198 (205)", "BVerfGE 65, 1 (43 f.), Rn. 156"
ZITAT_RE = re.compile(r"BVerfGE\s*\d+\s*,\s*\d+(?:\s*\(\d+[^)]*\))?(?:\s*,\s*Rn\.\s*\d+)?")


# ----------------------------------------------------------------------------- LLM
def llm_client() -> tuple[OpenAI, str]:
    if os.environ.get("LLM_PROVIDER", "openai").lower() == "gemini":
        client = OpenAI(
            api_key=os.environ["GEMINI_API_KEY"],
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )
        return client, os.environ.get("AGENT_MODEL", "gemini-2.5-flash")
    return OpenAI(), os.environ.get("AGENT_MODEL", "gpt-4.1-mini")


def vereinfache_schema(schema):
    """MCP liefert JSON-Schemas aus Pydantic. Manche LLM-APIs mögen 'anyOf: [X, null]'
    und 'title' nicht – wir vereinfachen das, ohne die Bedeutung zu ändern."""
    if isinstance(schema, dict):
        if "anyOf" in schema:
            ohne_null = [s for s in schema["anyOf"] if s.get("type") != "null"]
            if len(ohne_null) == 1:
                rest = {k: v for k, v in schema.items() if k != "anyOf"}
                return vereinfache_schema({**ohne_null[0], **rest})
        return {
            k: vereinfache_schema(v)
            for k, v in schema.items()
            if k != "title" and not (k == "default" and v is None)
        }
    if isinstance(schema, list):
        return [vereinfache_schema(s) for s in schema]
    return schema


def mcp_tools_als_openai_tools(tools) -> list[dict]:
    """Übersetzt MCP-Tool-Beschreibungen in das Function-Calling-Format des LLM."""
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": vereinfache_schema(t.input_schema),
            },
        }
        for t in tools
    ]


def ergebnis_als_text(ergebnis) -> str:
    if ergebnis.structured_content is not None:
        daten = ergebnis.structured_content.get("result", ergebnis.structured_content)
        text = json.dumps(daten, ensure_ascii=False)
    else:
        text = "\n".join(getattr(c, "text", "") for c in ergebnis.content)
    if len(text) > MAX_TOOL_ZEICHEN:
        text = text[:MAX_TOOL_ZEICHEN] + " … [gekürzt]"
    return ("FEHLER: " if ergebnis.is_error else "") + text


# --------------------------------------------------------------------------- Agent
class Rechercheagent:
    def __init__(self, session: ClientSession, llm: OpenAI, modell: str, tools: list[dict]):
        self.session, self.llm, self.modell, self.tools = session, llm, modell, tools
        self.verlauf: list[dict] = []
        self.protokoll: list[str] = []  # nachvollziehbare Spur aller Schritte

    async def tool_aufrufen(self, name: str, argumente: dict) -> str:
        self.protokoll.append(f"{name}({json.dumps(argumente, ensure_ascii=False)})")
        print(f"  🔧 {name}({json.dumps(argumente, ensure_ascii=False)})")
        return ergebnis_als_text(await self.session.call_tool(name, argumente))

    async def denken_und_handeln(self) -> str:
        """Die Agentenschleife (ReAct-Muster): LLM entscheidet -> Tool ausführen -> Ergebnis zurück."""
        for schritt in range(1, MAX_SCHRITTE + 1):
            antwort = self.llm.chat.completions.create(model=self.modell, messages=self.verlauf, tools=self.tools)
            nachricht = antwort.choices[0].message
            self.verlauf.append(nachricht.model_dump(exclude_none=True))

            if not nachricht.tool_calls:  # keine Werkzeuge mehr gewünscht -> fertig
                return nachricht.content or ""

            if nachricht.content:
                print(f"  💭 {nachricht.content.strip()[:300]}")
            for call in nachricht.tool_calls:
                argumente = json.loads(call.function.arguments or "{}")
                ergebnis = await self.tool_aufrufen(call.function.name, argumente)
                self.verlauf.append({"role": "tool", "tool_call_id": call.id, "content": ergebnis})

        # Schrittlimit erreicht: Modell zur Antwort mit dem bisherigen Stand zwingen
        self.verlauf.append({"role": "user", "content": "Schrittlimit erreicht. Antworte jetzt mit dem bisherigen Rechercheergebnis."})
        antwort = self.llm.chat.completions.create(model=self.modell, messages=self.verlauf)
        return antwort.choices[0].message.content or ""

    async def belege_pruefen(self, antwort: str) -> list[dict]:
        """Deterministische Kontrolle (kein LLM!): Jede Fundstelle in der Antwort wird geprüft."""
        ergebnisse = []
        for zitat in dict.fromkeys(m.group(0) for m in ZITAT_RE.finditer(antwort)):
            res = await self.session.call_tool("pruefe_fundstelle", {"zitat": zitat})
            daten = json.loads(ergebnis_als_text(res))
            ergebnisse.append({"zitat": zitat, "gueltig": daten.get("gueltig", False), "grund": daten.get("grund", "")})
        return ergebnisse

    async def recherchiere(self, frage: str) -> str:
        # Den Recherche-Workflow holen wir uns als MCP-Prompt vom Server
        prompt = await self.session.get_prompt("rechtsrecherche", {"frage": frage})
        self.verlauf = [{"role": m.role, "content": m.content.text} for m in prompt.messages]

        for runde in range(MAX_UEBERARBEITUNGEN + 1):
            print(f"\n▶ Recherche-Durchgang {runde + 1}")
            antwort = await self.denken_und_handeln()

            pruefung = await self.belege_pruefen(antwort)
            ungueltig = [p for p in pruefung if not p["gueltig"]]
            print(f"\n✔ Belegprüfung: {len(pruefung) - len(ungueltig)}/{len(pruefung)} Fundstellen gültig")
            for p in ungueltig:
                print(f"  ✘ {p['zitat']}: {p['grund']}")

            if not pruefung:
                feedback = "Deine Antwort enthält keine einzige Fundstelle. Belege jede tragende Aussage im Format 'BVerfGE Band, Seite (Pinpoint), Rn. X'."
            elif ungueltig:
                liste = "\n".join(f"- {p['zitat']}: {p['grund']}" for p in ungueltig)
                feedback = f"Die automatische Belegprüfung hat Fehler gefunden:\n{liste}\nKorrigiere diese Fundstellen (mit den Tools) oder streiche die darauf gestützten Aussagen."
            else:
                return antwort
            self.verlauf.append({"role": "user", "content": feedback})
        return antwort + "\n\n⚠ Hinweis: Nicht alle Fundstellen konnten verifiziert werden."


async def main(frage: str) -> None:
    llm, modell = llm_client()
    async with stdio_client(SERVER) as (lesen, schreiben):
        async with ClientSession(lesen, schreiben) as session:
            await session.initialize()
            tools = mcp_tools_als_openai_tools((await session.list_tools()).tools)
            print(f"Modell: {modell} | MCP-Tools: {[t['function']['name'] for t in tools]}")

            agent = Rechercheagent(session, llm, modell, tools)
            antwort = await agent.recherchiere(frage)

            print("\n" + "=" * 80 + "\nANTWORT\n" + "=" * 80)
            print(antwort)
            print(f"\n({len(agent.protokoll)} Tool-Aufrufe)")


if __name__ == "__main__":
    frage = " ".join(sys.argv[1:]) or "Wirken die Grundrechte auch zwischen Privaten, etwa bei einem Boykottaufruf?"
    asyncio.run(main(frage))
