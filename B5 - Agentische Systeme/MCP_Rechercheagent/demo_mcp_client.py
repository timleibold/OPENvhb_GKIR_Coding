# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=2.3,<3", "pandas>=3", "scikit-learn", "scipy"]
# ///
"""
MCP ohne LLM: Was passiert eigentlich zwischen Client und Server?

Dieses Skript startet den BVerfGE-Server als Unterprozess, führt den
MCP-Handshake durch und ruft Tools "von Hand" auf – genau das, was später
der Agent automatisch (vom LLM gesteuert) tut. Kein API-Key nötig.

    uv run --script demo_mcp_client.py
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(
    command=sys.executable,  # gleiche Python-Umgebung wie dieser Client
    args=[str(Path(__file__).with_name("bverfge_mcp_server.py"))],
)


def zeige(titel: str, ergebnis) -> None:
    print(f"\n=== {titel} ===")
    if hasattr(ergebnis, "structured_content") and ergebnis.structured_content is not None:
        daten = ergebnis.structured_content.get("result", ergebnis.structured_content)
    else:
        daten = [c.text for c in ergebnis.content]
    print(json.dumps(daten, ensure_ascii=False, indent=2)[:1500])


async def main() -> None:
    async with stdio_client(SERVER) as (lesen, schreiben):
        async with ClientSession(lesen, schreiben) as session:
            # 1) Handshake: Client und Server tauschen Fähigkeiten aus
            init = await session.initialize()
            print(f"Verbunden mit: {init.server_info.name} – {init.instructions}")

            # 2) Discovery: Was bietet der Server an?
            tools = await session.list_tools()
            print("\nTools:")
            for t in tools.tools:
                print(f"  - {t.name}: {t.description.splitlines()[0]}")
            print("Resources:", [str(r.uri) for r in (await session.list_resources()).resources])
            print("Resource-Templates:", [r.uri_template for r in (await session.list_resource_templates()).resource_templates])
            print("Prompts:", [p.name for p in (await session.list_prompts()).prompts])

            # 3) Tools aufrufen – das wird später das LLM entscheiden
            zeige(
                "suche_rechtsprechung",
                await session.call_tool("suche_rechtsprechung", {"anfrage": "Wechselwirkung allgemeine Gesetze Meinungsfreiheit", "top_k": 3, "abschnitt": "Begründetheit"}),
            )
            zeige("lies_randnummern", await session.call_tool("lies_randnummern", {"fundstelle": "Lüth", "von_rn": 25, "bis_rn": 25}))
            zeige("zitierende_entscheidungen", await session.call_tool("zitierende_entscheidungen", {"fundstelle": "BVerfGE 7, 198"}))
            zeige("pruefe_fundstelle (echt)", await session.call_tool("pruefe_fundstelle", {"zitat": "BVerfGE 65, 1 (43)"}))
            zeige("pruefe_fundstelle (erfunden)", await session.call_tool("pruefe_fundstelle", {"zitat": "BVerfGE 65, 1 (999)"}))

            # 4) Resource lesen und Prompt abrufen
            res = await session.read_resource("bverfge://entscheidung/7/198")
            print("\n=== Resource bverfge://entscheidung/7/198 ===\n" + res.contents[0].text[:500] + " …")
            prompt = await session.get_prompt("rechtsrecherche", {"frage": "Gilt die Meinungsfreiheit auch zwischen Privaten?"})
            print("\n=== Prompt 'rechtsrecherche' ===\n" + prompt.messages[0].content.text[:400] + " …")


if __name__ == "__main__":
    asyncio.run(main())
