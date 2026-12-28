"""Schritte 1 und 2: Links der amtlichen Sammlung (BVerfGE) sammeln und die Entscheidungen herunterladen.

Ausgangspunkt: https://www.bundesverfassungsgericht.de/DE/Entscheidungen/EntscheidungenAusDerAmtlichenSammlung/
Die Seiten werden unverändert in daten/html gespeichert; ausgewertet werden sie in aufbereitung.py.
"""

import ctypes
import json
import random
import re
import sys
import time
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

HIER = Path(__file__).resolve().parent
ORDNER = HIER / "daten"
REGISTER = ORDNER / "register"              # Bandübersichten (HTML)
HTML = ORDNER / "html"                      # Entscheidungen (HTML)
LINKS = ORDNER / "links.csv"
STATUS = ORDNER / "status.json"
LETZTER_ABRUF = ORDNER / "letzter_abruf.txt"

UEBERSICHT = ("https://www.bundesverfassungsgericht.de/DE/Entscheidungen/EntscheidungenAusDerAmtlichenSammlung/"
              "entscheidungenAusDerAmtlichenSammlung_node.html")
ENTSCHEIDUNGEN = "https://www.bundesverfassungsgericht.de/SharedDocs/Entscheidungen/DE"
USER_AGENT = "Mozilla/5.0 (compatible; BVerfGE-Datensatz/1.0; python-requests)"

PAUSE = (2, 5)                      # zufällig 2 bis 5 Sekunden zwischen zwei Abrufen (robots.txt empfiehlt 30)
SPERRPAUSEN = [60, 120, 300, 900, 1800]   # Wartezeiten, wenn der Server Verbindungen ablehnt; danach Halt
MONATE = ["januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september",
          "oktober", "november", "dezember"]


# ---------------------------------------------------------------- Hilfen

def sauber(text):
    return " ".join(text.replace("\xad", "").split())


def schreibe(pfad, inhalt):
    """Erst in eine Zwischendatei, damit ein Abbruch keine halbe Datei hinterlässt."""
    vorlaeufig = pfad.with_suffix(".tmp")
    vorlaeufig.write_text(inhalt, encoding="utf-8")
    vorlaeufig.replace(pfad)


def zeige_fortschritt(nr, gesamt, beginn, zaehler, text):
    """Eine Zeile, die sich selbst überschreibt."""
    balken = "█" * (nr * 25 // gesamt) + "░" * (25 - nr * 25 // gesamt)
    rest = timedelta(seconds=int((time.monotonic() - beginn) / nr * (gesamt - nr)))
    stand = ", ".join(f"{n} {name}" for name, n in zaehler.items())
    zeile = f"{balken} {nr / gesamt:6.1%}  {nr}/{gesamt}  Rest ca. {rest}  [{stand}]  {text}"
    print("\r" + zeile[:170].ljust(170), end="\n" if nr == gesamt else "", flush=True)


# ---------------------------------------------------------------- Abrufen

class Gesperrt(Exception):
    """Der Server nimmt auch nach langen Pausen keine Abrufe an."""


class Abrufer:
    """Holt Seiten nacheinander und mit Abstand; der Abstand gilt auch über Neustarts hinweg."""

    def warte(self):
        if LETZTER_ABRUF.exists():
            vergangen = time.time() - LETZTER_ABRUF.stat().st_mtime
            time.sleep(max(0, random.uniform(*PAUSE) - vergangen))

    def hole(self, url):
        """HTML der Seite oder None, wenn der Server sie nicht (fehlerfrei) liefert."""
        for sperrpause in SPERRPAUSEN + [None]:
            self.warte()
            try:
                antwort = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=60)
                grund = f"HTTP {antwort.status_code}"
                if antwort.status_code not in (403, 429, 503):
                    return antwort.content.decode("utf-8", errors="replace") if antwort.ok else None
            except requests.RequestException as fehler:
                grund = type(fehler).__name__
            finally:
                LETZTER_ABRUF.touch()
            if sperrpause:
                weiter = datetime.now() + timedelta(seconds=sperrpause)
                print(f"\n  Server nimmt nicht an ({grund}). Pause bis {weiter:%H:%M} Uhr.", flush=True)
                time.sleep(sperrpause)
        raise Gesperrt(grund)


def lade_begruendung(abrufer, url, html):
    """Manche Eilentscheidungen enthalten nur die Formel ("Begründung wird gesondert übermittelt").
    Die Begründung steht dann auf einer eigenen Seite, die das Register nicht verlinkt."""
    if not re.search(r"gesondert\s+übermittelt", html):
        return
    for adresse in begruendung_urls(url):
        seite = abrufer.hole(adresse)
        if seite and "ECLI:DE:BVerfG" in seite:
            schreibe(html_datei(adresse), seite)
            return


def begruendung_urls(url):
    """.../qs20040623_1bvq001904.html -> .../qs20040623a_1bvq001904.html, ...b_..."""
    return [re.sub(r"(\d{8})_", rf"\g<1>{zusatz}_", url) for zusatz in "ab"]


# ---------------------------------------------------------------- Schritt 1: Links sammeln

def lies_datum(text):
    """"Beschluss vom 16. Juli 1998" -> "16.07.1998" """
    m = re.search(r"(\d{1,2})\.\s*([a-zä]+)\s*(\d{4})", text.lower())
    return f"{int(m[1]):02d}.{MONATE.index(m[2]) + 1:02d}.{m[3]}" if m and m[2] in MONATE else ""


def lies_bandseite(html):
    """Alle Zeilen einer Bandübersicht, auch die ohne Link."""
    zeilen = []
    for zeile in BeautifulSoup(html, "html.parser").select("tr"):
        zellen = [sauber(z.get_text()) for z in zeile.find_all("td")]
        fundstelle = re.match(r"BVerfGE\s*(\d+)\s*,\s*(\d+)(?:\s*[-–]\s*(\d+))?", zellen[0]) if zellen else None
        if not fundstelle:
            continue
        zellen += [""] * (4 - len(zellen))
        # Einzelne Links sind fehlerhaft; verlässlich ist nur der Teil hinter "Entscheidungen/DE/".
        link = zeile.select_one('a[href*="/Entscheidungen/DE/"]')
        pfad = re.split(r"[?#]", link["href"].split("/Entscheidungen/DE/")[1])[0].removesuffix(".html") if link else ""
        tag = re.search(r"/[a-z]+(\d{4})(\d\d)(\d\d)[a-z]?_", pfad, flags=re.IGNORECASE)
        zeilen.append({
            "BVerfGE": f"BVerfGE {fundstelle[1]}, {fundstelle[2]}",
            "Band": int(fundstelle[1]), "Seite": int(fundstelle[2]), "Letzte_Seite": fundstelle[3] or "",
            "Art": zellen[1].split(" ")[0], "Datum": lies_datum(zellen[1]) or (f"{tag[3]}.{tag[2]}.{tag[1]}" if tag else ""), "Aktenzeichen": zellen[2],
            "Bezeichnung": zellen[3], "URL": f"{ENTSCHEIDUNGEN}/{pfad}.html" if pfad else "",
        })
    return zeilen


def sammle_links(neu=False):
    """Schritt 1: Links aus allen Bandübersichten sammeln. neu=True lädt die Übersichten frisch (für neue Bände)."""
    REGISTER.mkdir(parents=True, exist_ok=True)
    abrufer = Abrufer()
    print("Lade Übersicht der amtlichen Sammlung ...", flush=True)
    uebersicht = REGISTER / "uebersicht.html"
    if neu or not uebersicht.exists():
        schreibe(uebersicht, abrufer.hole(UEBERSICHT) or "")
    seite = BeautifulSoup(uebersicht.read_text(encoding="utf-8"), "html.parser")
    baende = {}
    for a in seite.select("a[href]"):
        band = re.search(r"band[_-]?(\d+[^/.?]*)\.html", a["href"], flags=re.IGNORECASE)
        if band and "AmtlichenSammlung" in a["href"]:
            baende[band[1]] = urljoin(UEBERSICHT, a["href"].split("?")[0])
    if not baende:
        uebersicht.unlink()
        raise RuntimeError("Keine Bandübersichten gefunden. Hat sich die Website geändert?")

    alle, beginn = [], time.monotonic()
    for nr, (band, url) in enumerate(baende.items(), 1):
        datei = REGISTER / f"band_{band}.html"
        if neu or not datei.exists():
            html = abrufer.hole(url)
            if not lies_bandseite(html or ""):
                raise RuntimeError(f"Bandübersicht {band} ist leer oder fehlt: {url}")
            schreibe(datei, html)
        zeilen = lies_bandseite(datei.read_text(encoding="utf-8"))
        alle += zeilen
        zeige_fortschritt(nr, len(baende), beginn, {}, f"Band {band}: {sum(bool(z['URL']) for z in zeilen)} "
                                                       f"von {len(zeilen)} Einträgen verlinkt")
    tabelle = pd.DataFrame(alle).sort_values(["Band", "Seite"], ascending=[False, True])
    tabelle.to_csv(LINKS, index=False, sep=";", encoding="utf-8-sig")
    verlinkt = tabelle[tabelle["URL"] != ""]
    print(f"\n{len(tabelle)} Einträge, {len(verlinkt)} verlinkt, {verlinkt['URL'].nunique()} verschiedene "
          f"Entscheidungen (abweichende Meinungen haben eigene Einträge).\nGespeichert: {LINKS}")
    return tabelle


# Hier führt der Link des Registers zu einer anderen Entscheidung.
RICHTIGE_LINKS = {
    "BVerfGE 90, 46": f"{ENTSCHEIDUNGEN}/1994/02/ls19940222_1bvl002185.html",   # Register: E 90, 60
    "BVerfGE 90, 60": f"{ENTSCHEIDUNGEN}/1994/02/ls19940222_1bvl003088.html",   # Register: ohne Link
    "BVerfGE 141, 56": f"{ENTSCHEIDUNGEN}/2015/12/rs20151216_2bvr195813.html",  # Register: Kammerbeschluss von 2013
}


def lies_links():
    """Verlinkte Entscheidungen, je Adresse ein Eintrag: der mit der niedrigsten Seitenzahl."""
    if not LINKS.exists():
        raise RuntimeError("Es gibt noch keine Linkliste. Zuerst: sammle_links()")
    tabelle = pd.read_csv(LINKS, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    tabelle["URL"] = tabelle["BVerfGE"].map(RICHTIGE_LINKS).fillna(tabelle["URL"])
    tabelle[["Band", "Seite"]] = tabelle[["Band", "Seite"]].astype(int)
    tabelle = tabelle[tabelle["URL"] != ""].sort_values(["Band", "Seite"], ascending=[False, True])
    return tabelle.drop_duplicates("URL").to_dict("records")


# ---------------------------------------------------------------- Schritt 2: Links abarbeiten

def html_datei(url):
    return HTML / url.rsplit("/", 1)[1].lower()


def lies_status():
    return json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}


def lade_entscheidungen(ab_band=1, bis_band=9999, stichprobe=None, erneut=False):
    """Schritt 2: Links nacheinander abarbeiten. Bereits geladene Entscheidungen werden übersprungen.

    stichprobe=5 lädt nur fünf Entscheidungen, gleichmäßig über die Bände verteilt.
    erneut=True versucht auch Seiten noch einmal, die der Server zuvor nicht geliefert hat.
    """
    HTML.mkdir(parents=True, exist_ok=True)
    faelle = [f for f in lies_links() if ab_band <= f["Band"] <= bis_band]
    status = lies_status()
    offen = [f for f in faelle if not html_datei(f["URL"]).exists() and (erneut or f["URL"] not in status)]
    print(f"{len(faelle)} Entscheidungen in der Linkliste, {len(offen)} noch abzurufen.")
    if stichprobe:
        offen = offen[:: max(1, len(offen) // stichprobe)][:stichprobe]
    if not offen:
        return
    print(f"Dieser Lauf: {len(offen)} Abrufe, etwa {timedelta(seconds=round(len(offen) * (sum(PAUSE) / 2 + 1)))}. "
          "Unterbrechen mit der Stopp-Schaltfläche; ein neuer Start macht an derselben Stelle weiter.", flush=True)
    if sys.platform == "win32":  # PC wach halten, solange das Skript läuft
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)

    abrufer, zaehler, beginn = Abrufer(), Counter(), time.monotonic()
    try:
        for nr, fall in enumerate(offen, 1):
            html = abrufer.hole(fall["URL"])
            if html and "ECLI:DE:BVerfG" in html:
                schreibe(html_datei(fall["URL"]), html)
                lade_begruendung(abrufer, fall["URL"], html)
                status.pop(fall["URL"], None)
                ergebnis = "geladen"
            else:
                ergebnis = status[fall["URL"]] = "nicht abrufbar"
            schreibe(STATUS, json.dumps(status, ensure_ascii=False, indent=1))
            zaehler[ergebnis] += 1
            zeige_fortschritt(nr, len(offen), beginn, zaehler, f"{fall['BVerfGE']} – {fall['Bezeichnung'][:60]}")
    except KeyboardInterrupt:
        print("\nUnterbrochen. Ein neuer Start macht an derselben Stelle weiter.")
    except Gesperrt as grund:
        print(f"\nDer Server nimmt weiterhin keine Abrufe an ({grund}). Bitte einige Stunden warten und die Zelle "
              "neu starten; sie macht an derselben Stelle weiter.")
    finally:
        if sys.platform == "win32":
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
