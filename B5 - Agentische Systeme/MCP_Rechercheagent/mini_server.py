import glob
from pathlib import Path

import pandas as pd
from mcp.server.mcpserver import MCPServer

# Die Daten aus Modul B3 laden (der Ordner liegt zwei Ebenen über dieser Datei)
datenordner = Path(__file__).resolve().parents[2] / "B3 - Recherche und Belegbarkeit (RAG, Deep Research)" / "data"
absaetze = pd.concat([pd.read_pickle(datei) for datei in glob.glob(str(datenordner / "*.pkl"))])
entscheidungen = absaetze[["Citation", "Titel", "Datum"]].drop_duplicates()

# ① Einen MCP-Server anlegen und ihm einen Namen geben
server = MCPServer("mini-bverfge")


# ② @server.tool() macht aus der Funktion ein Werkzeug für die KI
@server.tool()
def finde_entscheidung(stichwort: str) -> list[dict]:
    # ③ Der Docstring ist die "Bedienungsanleitung", die das LLM später liest:
    """Findet BVerfGE-Entscheidungen, deren Titel das Stichwort enthält (z.B. 'Lüth' oder 'Solange')."""
    treffer = entscheidungen[entscheidungen["Titel"].str.contains(stichwort, case=False, regex=False)]
    return treffer.to_dict("records")


if __name__ == "__main__":
    server.run()  # Server starten und auf Anfragen warten
