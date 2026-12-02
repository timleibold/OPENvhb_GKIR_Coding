# MCP-Rechercheagent: vom RAG (B3) zum agentischen Rechercheagenten (B5)

Das RAG-System aus Modul B3 (BVerfGE-Datensatz) wird über das **Model Context Protocol (MCP)** zu einem Rechercheagenten ausgebaut.

> **Einstieg:** Das Notebook [`../AI_Agent.ipynb`](../AI_Agent.ipynb) führt Schritt für Schritt durch alles. Es ist für Einsteiger:innen nach einer kurzen Python-Einführung gedacht und eignet sich als Grundlage für den Screencast. Die Dateien in diesem Ordner sind der „Maschinenraum“ dahinter.

## Warum MCP in B5?

MCP ist ein offener Standard, über den KI-Anwendungen (Clients) auf externe Werkzeuge und Daten (Server) zugreifen. Man kann es sich als „USB-C für KI-Agenten“ vorstellen: Ein Werkzeug wird **einmal** als MCP-Server gebaut und lässt sich danach in **jedem** MCP-fähigen Client nutzen, also im eigenen Python-Agenten genauso wie in Claude Desktop, Claude Code, ChatGPT, VS Code/Copilot oder Cursor.

Für B5 passt das gut, weil man daran den Unterschied zwischen **Werkzeug** und **Agent** zeigen kann:

| | RAG (B3) | Agent mit MCP (B5) |
|---|---|---|
| Ablauf | fest: Frage → 1× suchen → Antwort | flexibel: das LLM plant, sucht, liest, folgt Zitaten und sucht erneut |
| Wer entscheidet? | der Programmcode | das LLM wählt Tools und Reihenfolge |
| Belegprüfung | manuell durch den Menschen | eingebaut: Tool `pruefe_fundstelle` plus automatische Kontrolle |
| Wiederverwendbar? | nur im Notebook | jeder MCP-Client kann den Server nutzen |

## Vorschläge: Wie kann der Agent aussehen?

**Variante A – „RAG als ein Tool“ (Minimalbeispiel).**
Ein MCP-Server mit genau einem Tool `suche(frage)`. Das LLM entscheidet nur, *ob* und *wie oft* es sucht. Gut als erster Einstieg (ca. 30 Zeilen), allerdings noch kaum „agentisch“.

**Variante B – Juristischer Werkzeugkasten (hier umgesetzt ✅).**
Der Server bildet die Arbeitsschritte einer echten juristischen Recherche als Tools ab: suchen, im Kontext lesen, Zitaten vor- und rückwärts folgen und Belege prüfen. Dazu kommen MCP-*Resources* (Volltexte) und ein MCP-*Prompt* (Recherche-Workflow). Damit sind alle drei MCP-Bausteine an einem Beispiel zu sehen.

**Variante C – Mehrere Server, ein Agent.**
Der Agent verbindet sich gleichzeitig mit mehreren MCP-Servern, etwa
1. BVerfGE-Rechtsprechung (dieser Server),
2. Gesetzestexte (z.B. GG/BGB von gesetze-im-internet.de),
3. einem „Notizblock“-Server, in dem der Agent Zwischenergebnisse und eine Gliederung ablegt (Gedächtnis).
So wird sichtbar, dass ein Agent Fähigkeiten modular „einstecken“ kann. Der Python-Client unterstützt das über `ClientSessionGroup`.

**Variante D – Multi-Agent / Agent als MCP-Server.**
Ein „Planer“-Agent zerlegt die Frage in Rechtsfragen und gibt jede an einen Sub-Agenten weiter. Der Rechercheagent wird dabei *selbst* als MCP-Tool `recherchiere(rechtsfrage)` angeboten. Ein „Prüfer“-Agent kontrolliert am Ende die Belege. Das ist anspruchsvoll, zeigt aber gut, wie Deep-Research-Systeme aufgebaut sind.

**Variante E – Human in the Loop.**
Über MCP-*Elicitation* fragt der Server bei Unklarheiten beim Nutzer nach (z.B. „Meinen Sie Art. 5 Abs. 1 S. 1 oder S. 2 GG?“). Das Thema passt zu B5: Wie viel Autonomie soll ein juristischer Agent haben?

## Architektur der umgesetzten Variante B

```mermaid
flowchart LR
    U[Nutzer:in<br/>Rechtsfrage] --> A

    subgraph Client["MCP-Client (rechercheagent.py)"]
        A[Agentenschleife<br/>ReAct] <--> L[LLM<br/>OpenAI / Gemini]
        A --> P[Belegprüfung<br/>deterministisch]
        P -- Fehler gefunden --> A
    end

    subgraph Server["MCP-Server (bverfge_mcp_server.py)"]
        T1[suche_rechtsprechung]
        T2[lies_randnummern]
        T3[entscheidung_info]
        T4[zitierte_entscheidungen]
        T5[zitierende_entscheidungen]
        T6[pruefe_fundstelle]
        T7[gliederung_entscheidungsgruende]
        T8[rechtsfrage_in_entscheidung]
        T9[rechtsfrage_vergleichen]
        R[(Resources<br/>bverfge://…)]
        PR[[Prompt<br/>rechtsrecherche]]
    end

    A <-- "MCP über stdio<br/>(JSON-RPC)" --> Server
    Server --> K[bverfge_korpus.py<br/>BM25-Suche, Zitationsnetz]
    K --> D[(B3/data<br/>153.309 Absätze<br/>1.823 Entscheidungen)]

    C[Claude Desktop / Claude Code /<br/>andere MCP-Clients] -. gleicher Server .-> Server
```

### Die drei Schichten

| Datei | Rolle | weiß von … |
|---|---|---|
| `bverfge_korpus.py` | Fachlogik: Daten laden, BM25-Suche, Zitationsnetz, Fundstellenprüfung | Pandas, nicht von MCP oder LLM |
| `bverfge_mcp_server.py` | dünne MCP-Schicht: macht die Funktionen als Tools, Resources und Prompts verfügbar | MCP, nicht vom LLM |
| `../AI_Agent.ipynb` | **Lern-Notebook**: Mini-Server, Werkzeuge ausprobieren, Agent mit Belegprüfung | MCP und LLM |
| `mini_server.py` | kleinster möglicher MCP-Server mit einem Werkzeug (wird vom Notebook erzeugt) | MCP |
| `rechercheagent.py` | derselbe Agent als Kommandozeilenprogramm | MCP und LLM, nicht von Pandas |
| `demo_mcp_client.py` | zeigt das Protokoll „von Hand“ als Skript, ohne LLM und ohne API-Key | MCP |

### Die MCP-Bausteine im Server

| Baustein | Name | Zweck im Rechercheprozess |
|---|---|---|
| Tool | `suche_rechtsprechung` | Absätze finden (filterbar nach Abschnitt, Jahr, Entscheidung) |
| Tool | `lies_randnummern` | Treffer im Kontext lesen (Rn. davor/danach) |
| Tool | `entscheidung_info` | Überblick: Tenor, Gliederung, Aktenzeichen; Suche auch per Titel („Lüth“) |
| Tool | `zitierte_entscheidungen` | rückwärts zur Leitentscheidung |
| Tool | `zitierende_entscheidungen` | vorwärts zur aktuellen Rechtsprechung |
| Tool | `gliederung_entscheidungsgruende` | Inhaltsverzeichnis der Entscheidungsgründe aus den Gliederungsziffern (A., I., 1., a), aa) …) mit Obersätzen |
| Tool | `rechtsfrage_in_entscheidung` | einer **bekannten** Entscheidung eine konkrete Rechtsfrage stellen: sucht nur in deren Entscheidungsgründen und liefert die Passagen mit Nachbar-Rn. |
| Tool | `rechtsfrage_vergleichen` | dieselbe Rechtsfrage an mehrere Entscheidungen stellen, chronologisch sortiert (Rechtsprechungslinie) |
| Tool | `pruefe_fundstelle` | **Belegbarkeit**: Gibt es „BVerfGE 7, 198 (205)“ wirklich, und was steht dort? |
| Resource | `bverfge://entscheidungen` | Verzeichnis aller Entscheidungen |
| Resource-Template | `bverfge://entscheidung/{band}/{seite}` | Volltext einer Entscheidung |
| Prompt | `rechtsrecherche` | der Recherche-Workflow (Frage zerlegen → suchen → lesen → Zitaten folgen → prüfen) |

### Was macht den Agenten „agentisch“?

1. **Planung:** Das LLM zerlegt die Frage selbst in Teilfragen.
2. **Werkzeugwahl:** Das LLM entscheidet, welches Tool es wann aufruft. Der Code schreibt keine Reihenfolge vor.
3. **Iteration:** Bei schwachen Treffern formuliert der Agent die Suche um, z.B. mit Fachbegriffen oder Normen.
4. **Selbstkontrolle:** Nach der Antwort prüft der Client *deterministisch*, also ohne LLM, jede Fundstelle über `pruefe_fundstelle`. Ist eine Fundstelle falsch, bekommt das LLM die Fehler zurück und muss nachbessern (höchstens 2 Durchgänge).

Punkt 4 setzt die Idee aus `AI_Agent.ipynb` um: *„Agent kann prüfen und erneute Durchgänge machen mit einzelnen Rechtsfragen.“*

## Ausführen

Voraussetzung: [`uv`](https://docs.astral.sh/uv/). Die Abhängigkeiten stehen im Kopf der Skripte (PEP 723) und werden von `uv` automatisch installiert. Der Datensatz wird direkt aus `B3 - …/data` geladen; mit `BVERFGE_DATA_DIR` lässt sich ein anderer Ordner angeben.

```bash
cd "B5 - Agentische Systeme/MCP_Rechercheagent"
```

**Empfohlen: das Notebook.** Im Projektordner `uv sync` ausführen, dann `AI_Agent.ipynb` mit dem Kernel `.venv` öffnen.

**Alternativ als Skripte:**

**1. Das Protokoll ohne LLM ansehen** (kein API-Key nötig):

```bash
uv run --script demo_mcp_client.py
```

**2. Den Agenten starten:**

```bash
echo "OPENAI_API_KEY=sk-..." > ../.env
```

```bash
uv run --script rechercheagent.py "Wirken die Grundrechte auch zwischen Privaten, etwa bei einem Boykottaufruf?"
```

Gemini statt OpenAI: In `.env` die Werte `LLM_PROVIDER=gemini` und `GEMINI_API_KEY=...` setzen. Gemini wird über seine OpenAI-kompatible Schnittstelle angesprochen. Das Modell lässt sich mit `AGENT_MODEL=...` wählen.

**3. Den Server im MCP Inspector testen** (Weboberfläche, Node.js erforderlich):

```bash
npx @modelcontextprotocol/inspector uv run --script bverfge_mcp_server.py
```

**4. Denselben Server in Claude Code oder Claude Desktop nutzen:**

```bash
claude mcp add bverfge -- uv run --script "$PWD/bverfge_mcp_server.py"
```

Für Claude Desktop trägt man in `claude_desktop_config.json` Folgendes ein (Pfad anpassen):

```json
{
  "mcpServers": {
    "bverfge": {
      "command": "uv",
      "args": ["run", "--script", "/ABSOLUTER/PFAD/B5 - Agentische Systeme/MCP_Rechercheagent/bverfge_mcp_server.py"]
    }
  }
}
```

Damit lässt sich der Lerneffekt gut zeigen: **derselbe Server, ein anderer Agent, ohne eine Zeile Code zu ändern.**

## Grenzen und Ausbaustufen

- **Stichwort- statt semantischer Suche:** Die Spalte `Text-Embeddings` ist im Datensatz noch leer. Deshalb nutzt der Server vorerst BM25, das ohne API-Kosten läuft. Sobald die Embeddings aus B3 vorliegen, lässt sich in `BVerfGEKorpus.suche` eine Vektorsuche ergänzen, etwa als hybride Suche mit BM25 und Embeddings. Am MCP-Server und am Agenten ändert sich dabei nichts.
- **Belegprüfung prüft die Existenz, nicht den Inhalt:** `pruefe_fundstelle` stellt sicher, dass die Fundstelle existiert, und gibt den Originaltext zurück. Ob der Text die Aussage *inhaltlich* trägt, muss das LLM (oder ein zweiter „Prüfer-Agent“, siehe Variante D) beurteilen, und am Ende der Mensch.
- **Datensatz:** Der Agent kennt nur die BVerfGE-Entscheidungen der amtlichen Sammlung. Kammerentscheidungen, Fachgerichte und Literatur fehlen. Darauf weist der Prompt das LLM ausdrücklich hin.
- **MCP-SDK-Version:** Der Code nutzt das Python-SDK `mcp` 2.x (`MCPServer`). In älteren Tutorials heißt die Klasse noch `FastMCP` (SDK 1.x).
