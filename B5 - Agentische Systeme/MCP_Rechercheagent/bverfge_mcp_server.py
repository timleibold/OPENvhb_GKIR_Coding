# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=2.3,<3", "pandas>=3", "scikit-learn", "scipy"]
# ///
"""
MCP-Server "bverfge-recherche": stellt den BVerfGE-Datensatz aus Modul B3 als
standardisierte Werkzeuge für KI-Agenten bereit.

MCP kennt drei Bausteine (alle drei kommen hier vor):
  - Tools      -> Funktionen, die das LLM selbstständig aufruft (Suche, Lesen, Prüfen …)
  - Resources  -> Daten, die der Client lesen kann (z.B. eine ganze Entscheidung)
  - Prompts    -> vorgefertigte Arbeitsanweisungen (hier: der Recherche-Workflow)

Start (der Server spricht über stdin/stdout mit dem Client):
    uv run --script bverfge_mcp_server.py

Testen im Browser mit dem offiziellen MCP Inspector:
    npx @modelcontextprotocol/inspector uv run --script bverfge_mcp_server.py

WICHTIG bei stdio-Servern: niemals print() auf stdout – das würde das Protokoll
stören. Log-Ausgaben gehen nach stderr.
"""

from __future__ import annotations

import logging
import sys
from functools import lru_cache
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from pydantic import Field

from bverfge_korpus import BVerfGEKorpus

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="[bverfge-server] %(message)s")
log = logging.getLogger(__name__)

mcp = MCPServer(
    "bverfge-recherche",
    instructions=(
        "Recherche in den Entscheidungen des Bundesverfassungsgerichts (amtliche Sammlung BVerfGE). "
        "Typischer Ablauf: suche_rechtsprechung -> lies_randnummern bzw. rechtsfrage_in_entscheidung -> "
        "zitierte_/zitierende_entscheidungen (Zitaten folgen) -> pruefe_fundstelle (jeden Beleg prüfen)."
    ),
)


@lru_cache(maxsize=1)
def korpus() -> BVerfGEKorpus:
    """Lädt den Datensatz erst beim ersten Tool-Aufruf (schneller Serverstart)."""
    log.info("Lade BVerfGE-Datensatz …")
    k = BVerfGEKorpus()
    log.info("%d Absätze aus %d Entscheidungen geladen.", len(k.df), k.df["Citation"].nunique())
    return k


Abschnitt = Literal["Entscheidungsformel", "Tatbestand", "Zulässigkeit", "Begründetheit", "Entscheidungsgründe", "Sondervotum"]


# =============================================================================
# TOOLS – das LLM entscheidet selbst, wann es welches Werkzeug aufruft.
# Docstring und Parameterbeschreibungen werden dem Modell als "Bedienungsanleitung"
# übermittelt. Sie sind deshalb genauso wichtig wie der Code!
# =============================================================================


@mcp.tool()
def suche_rechtsprechung(
    anfrage: Annotated[str, Field(description="Suchbegriffe, möglichst juristische Fachbegriffe, z.B. 'Wechselwirkung allgemeine Gesetze Meinungsfreiheit'")],
    top_k: Annotated[int, Field(ge=1, le=20, description="Anzahl Treffer")] = 8,
    abschnitt: Annotated[Abschnitt | None, Field(description="Nur in diesem Teil der Entscheidungen suchen. 'Begründetheit' liefert meist die tragenden Rechtsausführungen.")] = None,
    ab_jahr: Annotated[int | None, Field(description="Nur Entscheidungen ab diesem Jahr")] = None,
    bis_jahr: Annotated[int | None, Field(description="Nur Entscheidungen bis zu diesem Jahr")] = None,
    nur_entscheidung: Annotated[str | None, Field(description="Nur innerhalb einer Entscheidung suchen, z.B. 'BVerfGE 65, 1'")] = None,
) -> list[dict]:
    """Durchsucht alle Urteilsabsätze der BVerfGE (Stichwortsuche, BM25-Ranking).

    Liefert die relevantesten Absätze mit Fundstelle, Randnummer und Textauszug.
    Die Suche ist lexikalisch: Bei wenigen Treffern Synonyme bzw. andere
    Fachbegriffe probieren und die Frage in Teilfragen zerlegen.
    """
    treffer = korpus().suche(anfrage, top_k, abschnitt, ab_jahr, bis_jahr, nur_entscheidung)
    return [t.als_dict(max_zeichen=500) for t in treffer]


@mcp.tool()
def lies_randnummern(
    fundstelle: Annotated[str, Field(description="Fundstelle oder Titel, z.B. 'BVerfGE 7, 198' oder 'Lüth'")],
    von_rn: Annotated[int, Field(ge=0, description="Erste Randnummer (0 = Entscheidungsformel)")],
    bis_rn: Annotated[int | None, Field(description="Letzte Randnummer (max. 10 Rn. pro Aufruf)")] = None,
) -> list[dict]:
    """Liest den vollständigen Text einzelner Randnummern einer Entscheidung.

    Nutze dies, um Suchtreffer im Zusammenhang zu lesen (z.B. Rn. davor/danach),
    bevor du eine Aussage auf sie stützt.
    """
    bis = von_rn if bis_rn is None else min(bis_rn, von_rn + 9)
    return [t.als_dict(max_zeichen=None) for t in korpus().lies_randnummern(fundstelle, von_rn, bis)]


@mcp.tool()
def entscheidung_info(
    fundstelle: Annotated[str, Field(description="Fundstelle oder (Teil des) Titel(s), z.B. 'BVerfGE 65, 1' oder 'Volkszählung'")],
) -> dict:
    """Überblick über eine Entscheidung: Titel, Datum, Aktenzeichen, Tenor,
    Gliederung (welche Rn. gehören zu Zulässigkeit/Begründetheit …),
    meistzitierte Vorentscheidungen und spätere Entscheidungen, die sie zitieren."""
    info = korpus().entscheidung_info(fundstelle)
    if info is None:
        return {"fehler": f"Keine Entscheidung zu '{fundstelle}' gefunden.", "vorschlaege": korpus().finde_titel(fundstelle.split()[0])}
    return info


@mcp.tool()
def zitierte_entscheidungen(
    fundstelle: Annotated[str, Field(description="Fundstelle der zitierenden Entscheidung, z.B. 'BVerfGE 152, 152'")],
    rn: Annotated[int | None, Field(description="Optional: nur Zitate in dieser Randnummer")] = None,
) -> list[dict]:
    """Welche früheren BVerfGE-Entscheidungen werden hier zitiert? (Zitaten 'rückwärts' folgen)

    Hilft, die Leitentscheidungen zu finden, auf die sich eine Argumentation stützt.
    """
    return korpus().zitierte_entscheidungen(fundstelle, rn)


@mcp.tool()
def zitierende_entscheidungen(
    fundstelle: Annotated[str, Field(description="Fundstelle der zitierten Entscheidung, z.B. 'BVerfGE 7, 198'")],
) -> list[dict]:
    """Welche späteren Entscheidungen zitieren diese Entscheidung? (Zitaten 'vorwärts' folgen)

    Hilft, die Fortentwicklung einer Rechtsprechungslinie zu verfolgen.
    """
    return korpus().zitierende_entscheidungen(fundstelle)


# --- Rechtsfragen gezielt an die Entscheidungsgründe stellen -------------------


@mcp.tool()
def gliederung_entscheidungsgruende(
    fundstelle: Annotated[str, Field(description="Fundstelle oder Titel, z.B. 'BVerfGE 7, 198' oder 'Lüth'")],
) -> dict:
    """Inhaltsverzeichnis der Entscheidungsgründe: Gliederungspunkte (A., I., 1., a), aa) …)
    jeweils mit Randnummer und erstem Satz (Obersatz).

    Nutze dies, um dich in einer langen Entscheidung zu orientieren und die
    Randnummern zu finden, an denen eine bestimmte Frage behandelt wird.
    """
    return korpus().gliederung_entscheidungsgruende(fundstelle) or {"fehler": f"Keine Entscheidung zu '{fundstelle}' gefunden."}


@mcp.tool()
def rechtsfrage_in_entscheidung(
    fundstelle: Annotated[str, Field(description="Die Entscheidung, die befragt werden soll, z.B. 'BVerfGE 7, 198' oder 'Lüth'")],
    rechtsfrage: Annotated[str, Field(description="Konkrete Rechtsfrage, z.B. 'Sind Normen des Zivilrechts allgemeine Gesetze im Sinne von Art. 5 Abs. 2 GG?'")],
    top_k: Annotated[int, Field(ge=1, le=8, description="Anzahl Fundstellen")] = 4,
    mit_sondervotum: Annotated[bool, Field(description="Auch abweichende Meinungen (Sondervoten) durchsuchen")] = False,
) -> dict:
    """Stellt EINER Entscheidung eine konkrete Rechtsfrage: Durchsucht nur deren
    Entscheidungsgründe (nicht den Tatbestand) und liefert die einschlägigen
    Passagen samt benachbarter Randnummern als Kontext.

    Ideal, wenn die maßgebliche Entscheidung schon bekannt ist und man wissen will,
    was genau sie zu einer bestimmten Frage sagt.
    """
    return korpus().rechtsfrage_in_entscheidung(fundstelle, rechtsfrage, top_k, 1, mit_sondervotum) or {
        "fehler": f"Keine Entscheidung zu '{fundstelle}' gefunden."
    }


@mcp.tool()
def rechtsfrage_vergleichen(
    rechtsfrage: Annotated[str, Field(description="Die Rechtsfrage, die an alle Entscheidungen gestellt wird")],
    fundstellen: Annotated[list[str], Field(min_length=2, max_length=8, description="Zu vergleichende Entscheidungen, z.B. ['BVerfGE 7, 198', 'BVerfGE 124, 300']")],
) -> list[dict]:
    """Stellt dieselbe Rechtsfrage an mehrere Entscheidungen und sortiert die Antworten
    chronologisch. So wird eine Rechtsprechungslinie sichtbar: Wurde ein Maßstab
    bestätigt, weiterentwickelt oder aufgegeben?
    """
    return korpus().rechtsfrage_vergleichen(rechtsfrage, fundstellen)


# --- Belegprüfung ---------------------------------------------------------------


@mcp.tool()
def pruefe_fundstelle(
    zitat: Annotated[str, Field(description="Zitat in juristischer Form, z.B. 'BVerfGE 7, 198 (205)' oder 'BVerfGE 65, 1, Rn. 150'")],
) -> dict:
    """Belegprüfung: Existiert diese Fundstelle wirklich, und was steht dort?

    Gibt den Originaltext an der zitierten Seite/Randnummer zurück. Vor der
    finalen Antwort JEDE verwendete Fundstelle damit prüfen und abgleichen,
    ob der Text die eigene Aussage tatsächlich trägt.
    """
    return korpus().pruefe_fundstelle(zitat)


# =============================================================================
# RESOURCES – Daten, die ein Client direkt laden kann (ohne dass das LLM ein
# Tool "aufruft"). In Claude Desktop kann man sie z.B. per Büroklammer anhängen.
# =============================================================================


@mcp.resource("bverfge://entscheidungen", mime_type="application/json")
def liste_entscheidungen() -> list[dict]:
    """Verzeichnis aller Entscheidungen im Datensatz (Fundstelle, Titel, Datum)."""
    return korpus().alle_entscheidungen()


@mcp.resource("bverfge://entscheidung/{band}/{seite}", mime_type="text/markdown")
def volltext(band: int, seite: int) -> str:
    """Volltext einer Entscheidung als Markdown, z.B. bverfge://entscheidung/7/198"""
    k = korpus()
    info = k.entscheidung_info(f"BVerfGE {band}, {seite}")
    if info is None:
        return f"Keine Entscheidung BVerfGE {band}, {seite} im Datensatz."
    absaetze = k.lies_randnummern(info["fundstelle"], 0, info["anzahl_randnummern"])
    zeilen = [f"# {info['fundstelle']} – {info['titel']} ({info['datum']}, {info['aktenzeichen']})", ""]
    for t in absaetze:
        rn = "Tenor" if t.randnummer == "Entscheidungsformel" else f"Rn. {t.randnummer}"
        zeilen.append(f"**{rn}** ({t.fundstelle_seite}) {t.text}\n")
    return "\n".join(zeilen)


# =============================================================================
# PROMPTS – wiederverwendbare Arbeitsanweisungen. Der Agent (oder der Nutzer in
# Claude Desktop über das "+"-Menü) holt sich so den Recherche-Workflow vom Server.
# =============================================================================


@mcp.prompt(title="Rechtsprechungsrecherche (BVerfGE)")
def rechtsrecherche(frage: str) -> str:
    """Systematische, belegte Recherche zu einer verfassungsrechtlichen Frage."""
    return f"""Du bist ein sorgfältiger juristischer Rechercheassistent für die Rechtsprechung
des Bundesverfassungsgerichts. Beantworte die folgende Frage ausschließlich auf Grundlage
der Werkzeuge des Servers 'bverfge-recherche'.

FRAGE: {frage}

Arbeitsweise:
1. Zerlege die Frage in 2-4 konkrete Rechtsfragen (z.B. Schutzbereich, Eingriff, Rechtfertigung).
2. Recherchiere jede Teilfrage mit `suche_rechtsprechung`. Formuliere bei schwachen Treffern
   die Suchbegriffe um (Fachbegriffe, Synonyme, Normen wie 'Art. 5 Abs. 1 GG').
3. Lies vielversprechende Treffer mit `lies_randnummern` im Kontext. Ist die maßgebliche
   Entscheidung gefunden, stelle ihr die Teilfrage direkt mit `rechtsfrage_in_entscheidung`
   (Orientierung vorab mit `gliederung_entscheidungsgruende`). Mehrere Entscheidungen zur
   selben Frage vergleichst du mit `rechtsfrage_vergleichen`.
4. Folge Zitaten: `zitierte_entscheidungen` führt zur Leitentscheidung,
   `zitierende_entscheidungen` zur aktuellen Rechtsprechung.
5. Prüfe JEDE Fundstelle, die du verwenden willst, mit `pruefe_fundstelle`.
   Stützt der Originaltext deine Aussage nicht, streiche oder korrigiere sie.
6. Antworte strukturiert (Ergebnis vorab, dann Begründung je Teilfrage).
   Jede tragende Aussage braucht einen Beleg im Format 'BVerfGE Band, Seite (Pinpoint), Rn. X'.
   Kennzeichne klar, wo der Datensatz keine Antwort hergibt. Erfinde keine Fundstellen.
"""


if __name__ == "__main__":
    mcp.run()  # Standard-Transport: stdio
