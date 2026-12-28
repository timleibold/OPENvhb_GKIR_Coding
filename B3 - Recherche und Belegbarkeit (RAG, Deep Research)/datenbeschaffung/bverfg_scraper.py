"""Baut den BVerfGE-Datensatz aus den Texten der Website des Bundesverfassungsgerichts neu auf.

    uv run python bverfg_scraper.py laden         # Entscheidungen herunterladen (fortsetzbar)
    uv run python bverfg_scraper.py aufbereiten   # HTML -> Tabellen im Format des alten Datensatzes

Die Adressen stammen aus dem Register "Entscheidungen aus der amtlichen Sammlung" auf der Website.
Es nennt zu jeder BVerfGE-Fundstelle Datum, Aktenzeichen und, soweit online, den Link zum Volltext.
Die Trefferliste der Entscheidungssuche wird nicht abgerufen, weil robots.txt sie (/SiteGlobals/)
für automatische Zugriffe sperrt. Von dort stammt auch die Vorgabe von 30 Sekunden je Abruf.
"""

import argparse
import itertools
import json
import re
import sys
import time
import unicodedata
from collections import Counter
from datetime import timedelta
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

HIER = Path(__file__).resolve().parent
ALT = HIER.parent / "Archiv" / "data"
HTML = HIER / "html"
NEU = HIER / "data_neu"
STATUS = HTML / "_status.json"

REGISTER = HTML / "_register.json"

ENTSCHEIDUNGEN = "https://www.bundesverfassungsgericht.de/SharedDocs/Entscheidungen/DE"
REGISTER_URL = ("https://www.bundesverfassungsgericht.de/DE/Entscheidungen/EntscheidungenAusDerAmtlichenSammlung/"
                "_functions/akkordeon_band{}.html")
BAENDE = ["1-9"] + [f"{b}-{b + 9}" for b in range(10, 180, 10)]
USER_AGENT = "Mozilla/5.0 (compatible; BVerfGE-Datensatz/1.0; python-requests)"
PAUSE = 30        # Sekunden zwischen zwei Abrufen, Crawl-delay laut robots.txt
VERSUCHE = 4      # je Adresse bei Netz- oder Serverfehlern, die Pause wächst dabei: 60, 90, 120 Sekunden
FEHLER_MAX = 3    # so viele Fehler in Folge deuten auf eine Sperre oder Störung: anhalten
TEILE = 10

# Im Register mit falscher Seitenzahl oder gar nicht verzeichnet (Stand Dezember 2026).
REGISTER_NACHTRAG = {
    "BVerfGE 142, 74": ("2016/05/rs20160531_1bvr158513", "31.05.2016", "1 BvR 1585/13"),
    "BVerfGE 106, 275": ("2002/12/ls20021217_1bvl002895", "17.12.2002", "1 BvL 28, 29, 30/95"),
    "BVerfGE 107, 395": ("2003/04/up20030430_1pbvu000102", "30.04.2003", "1 PBvU 1/02"),
}


# ---------------------------------------------------------------- alter Datensatz

def lade_alt():
    """Alter Datensatz. Die erste der beiden Spalten "Aktenzeichen" enthält die BVerfGE-Fundstelle."""
    dateien = [ALT / f"bverfge_cases_part_{i}.pkl" for i in range(1, TEILE + 1)]
    df = pd.concat([pd.read_pickle(d) for d in dateien], ignore_index=True)
    spalten = list(df.columns)
    df.columns = ["BVerfGE"] + spalten[1:]
    return df, spalten


def dateiname(bverfge):
    """"BVerfGE 130, 212" -> "bverfge_130_212" """
    return "_".join(re.findall(r"\w+", bverfge)).lower()


# ---------------------------------------------------------------- Herunterladen

class Abrufer:
    def __init__(self, pause):
        self.pause = pause
        self.letzter = None
        self.sitzung = requests.Session()
        self.sitzung.headers["User-Agent"] = USER_AGENT

    def hole(self, url):
        """HTML der Seite oder None, wenn es sie nicht gibt (404)."""
        for versuch in range(1, VERSUCHE + 1):
            if self.letzter is not None:
                time.sleep(max(0, self.letzter + self.pause * versuch - time.monotonic()))
            try:
                antwort = self.sitzung.get(url, timeout=60)
                self.letzter = time.monotonic()
                if antwort.status_code == 404:
                    return None
                antwort.raise_for_status()
                return antwort.content.decode("utf-8")
            except requests.RequestException as fehler:
                self.letzter = time.monotonic()
                letzter_fehler = fehler
        raise letzter_fehler


def zeige_fortschritt(nr, gesamt, beginn, zaehler, text):
    anteil = nr / gesamt
    balken = "█" * int(anteil * 25) + "░" * (25 - int(anteil * 25))
    vergangen = time.monotonic() - beginn
    rest = timedelta(seconds=int(vergangen / nr * (gesamt - nr)))
    stand = ", ".join(f"{n} {name}" for name, n in zaehler.items())
    print(f"{balken} {anteil:6.1%}  {nr}/{gesamt}  Rest ca. {rest}  [{stand}]  {text}", flush=True)


def schreibe(pfad, inhalt):
    """Erst in eine Zwischendatei, damit ein Abbruch keine halbe Datei hinterlässt."""
    vorlaeufig = pfad.with_suffix(".tmp")
    vorlaeufig.write_text(inhalt, encoding="utf-8")
    vorlaeufig.replace(pfad)


def lies_status():
    return json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}


def lies_registerseite(html):
    """{"BVerfGE 99, 185": {"url": ..., "datum": ..., "aktenzeichen": ...}, ...}; url ist None, wenn nicht online."""
    eintraege = {}
    for zeile in BeautifulSoup(html, "html.parser").select("tr"):
        zellen = zeile.find_all("td")
        fundstelle = re.match(r"BVerfGE\s*(\d+)\s*,\s*(\d+)", sauber(zellen[0].get_text())) if zellen else None
        if not fundstelle or len(zellen) < 3:
            continue
        link = zeile.select_one('a[href*="/SharedDocs/Entscheidungen/DE/"]')
        # Einzelne Links im Register sind fehlerhaft; verlässlich ist nur der Teil hinter "Entscheidungen/DE/".
        pfad = link["href"].split("/Entscheidungen/DE/")[1].split("?")[0].removesuffix(".html") if link else None
        url = f"{ENTSCHEIDUNGEN}/{pfad}.html" if link else None
        tag = re.search(r"/[a-z]+(\d{4})(\d\d)(\d\d)[a-z]?_", url or "", flags=re.IGNORECASE)
        eintraege[f"BVerfGE {fundstelle[1]}, {fundstelle[2]}"] = {
            "url": url,
            "datum": f"{tag[3]}.{tag[2]}.{tag[1]}" if tag else None,
            "aktenzeichen": sauber(zellen[2].get_text()),
        }
    return eintraege


def vermutete_adresse(datum, aktenzeichen):
    """2 BvC 3/11 vom 31.01.2012 -> .../2012/01/cs20120131_2bvc000311.html (nur Senatsentscheidungen)"""
    az = re.search(r"\b([12]) ?Bv([A-Z]) ?(\d+)[^/]*/(\d\d)\b", aktenzeichen, flags=re.IGNORECASE)
    if not az:
        return None
    tag, monat, jahr = datum.split(".")
    art = az[2].lower()
    return f"{ENTSCHEIDUNGEN}/{jahr}/{monat}/{art}s{jahr}{monat}{tag}_{az[1]}bv{art}{int(az[3]):04d}{az[4]}.html"


def lade_register(abrufer):
    """Lädt die 18 Registerseiten einmalig und speichert das Ergebnis."""
    register = json.loads(REGISTER.read_text(encoding="utf-8")) if REGISTER.exists() else {}
    offen = [b for b in BAENDE if b not in register]
    if offen:
        print(f"Lade Register der amtlichen Sammlung ({len(offen)} Seiten) ...", flush=True)
    beginn = time.monotonic()
    for nr, baende in enumerate(offen, 1):
        html = abrufer.hole(REGISTER_URL.format(baende))
        eintraege = lies_registerseite(html or "")
        if not eintraege:
            sys.exit(f"Registerseite zu Band {baende} ist leer. Hat sich die Website geändert?")
        register[baende] = eintraege
        schreibe(REGISTER, json.dumps(register, ensure_ascii=False, indent=1))
        zeige_fortschritt(nr, len(offen), beginn, {}, f"Band {baende}: {len(eintraege)} Entscheidungen")
    ergebnis = {f: e for seite in register.values() for f, e in seite.items()}
    for fundstelle, (pfad, datum, aktenzeichen) in REGISTER_NACHTRAG.items():
        ergebnis.setdefault(fundstelle, {"url": f"{ENTSCHEIDUNGEN}/{pfad}.html", "datum": datum, "aktenzeichen": aktenzeichen})
    return ergebnis


def laden(args):
    HTML.mkdir(exist_ok=True)
    print("Lade alten Datensatz ...", flush=True)
    alt, _ = lade_alt()
    faelle = alt.drop_duplicates("BVerfGE")[["BVerfGE", "Titel", "Datum"]].copy()
    abrufer = Abrufer(args.pause)
    register = lade_register(abrufer)

    faelle["jahr"] = faelle["Datum"].str[-4:].astype(int)
    faelle = faelle.sort_values("jahr", ascending=False, kind="stable")  # neueste zuerst
    faelle = faelle[faelle["jahr"].between(args.ab_jahr, args.bis_jahr)]
    if args.nur:
        faelle = faelle[faelle["BVerfGE"].isin(args.nur)]
    faelle["url"] = [register.get(b, {}).get("url") for b in faelle["BVerfGE"]]
    print(f"{len(faelle)} Entscheidungen ausgewählt, {faelle['url'].notna().sum()} davon im Register verlinkt.")
    if args.ohne_link:
        faelle["url"] = [url or vermutete_adresse(datum, register.get(b, {}).get("aktenzeichen", ""))
                         for b, datum, url in zip(faelle["BVerfGE"], faelle["Datum"], faelle["url"])]
    online = faelle[faelle["url"].notna()].to_dict("records")

    status = lies_status()
    offen = [f for f in online if not (HTML / f"{dateiname(f['BVerfGE'])}.html").exists()
             and (args.erneut or status.get(f["BVerfGE"]) != "nicht gefunden")]
    print(f"Noch abzurufen: {len(offen)}")
    offen = offen[: args.limit]
    print(f"Dieser Lauf: {len(offen)} Abrufe, mindestens {timedelta(seconds=len(offen) * args.pause)}. "
          "Abbrechen mit Strg+C, ein neuer Start macht an derselben Stelle weiter.", flush=True)

    zaehler, beginn, fehler_in_folge = Counter(), time.monotonic(), 0
    for nr, fall in enumerate(offen, 1):
        try:
            html = abrufer.hole(fall["url"])
            fehler_in_folge = 0
            if html and "ECLI:DE:BVerfG" in html:
                schreibe(HTML / f"{dateiname(fall['BVerfGE'])}.html", html)
                ergebnis = "geladen"
            else:
                ergebnis = "nicht gefunden"
        except (requests.RequestException, UnicodeDecodeError) as fehler:
            ergebnis = f"Fehler: {fehler}"  # der nächste Start versucht es neu
            fehler_in_folge += 1
        status[fall["BVerfGE"]] = ergebnis
        schreibe(STATUS, json.dumps(status, ensure_ascii=False, indent=1))
        zaehler[ergebnis.split(":")[0]] += 1
        zeige_fortschritt(nr, len(offen), beginn, zaehler, f"{fall['BVerfGE']} – {fall['Titel']}: {ergebnis}")
        if fehler_in_folge == FEHLER_MAX:
            sys.exit(f"{FEHLER_MAX} Fehler in Folge: Der Server ist gestört oder blockt. Bitte einige Stunden warten "
                     "und dann neu starten; das Skript macht an derselben Stelle weiter.")
    print("Fertig. Weiter mit: uv run python bverfg_scraper.py aufbereiten")


# ---------------------------------------------------------------- HTML lesen

GLIEDERUNG = re.compile(r"(?:[A-Z]|[IVX]+|\d+|[a-z]{1,3}|\(?(?:\d+|[a-z]{1,3})\))[.)]?")


IST_GRUENDE = re.compile(r"(?:G ?r ?ü ?n ?d ?e|T ?a ?t ?b ?e ?s ?t ?a ?n ?d) ?:?", re.IGNORECASE)


def sauber(text):
    return " ".join(text.replace("\xad", "").split())


def ist_gliederung(text):
    """True für reine Gliederungszeichen wie "A.", "II." oder "B. - I."."""
    teile = [t for t in re.split(r"[\s\-–]+", text) if t]
    return bool(teile) and len(text) <= 20 and all(GLIEDERUNG.fullmatch(t) for t in teile)


def nummeriere_listen(seite):
    """Schreibt die Nummern von Aufzählungen, die sonst erst der Browser anzeigt, in den Text."""
    for liste in seite.select("div.entscheidung ol, div.c-decision ol"):
        start = int(liste["start"]) if liste.get("start", "").isdecimal() else 1
        for nr, punkt in enumerate(liste.find_all("li", recursive=False), start):
            stil = liste.get("style", "") + punkt.get("style", "")
            nummer = punkt.get("data-aufz") or ("" if "none" in stil else f"{nr}. ")
            if nummer and not re.match(r"\s*\(?\w{1,3}[.)]\s", punkt.get_text()):
                punkt.insert(0, nummer)


def blocktext(block):
    """Text eines Blocks; mehrere Textabsätze darin werden mit Zeilenumbruch getrennt."""
    for umbruch in block.find_all("br"):
        umbruch.replace_with(" ")
    if block.find(["table", "li"]):
        return sauber(block.get_text(" "))
    teile = [sauber(p.get_text()) for p in block.find_all("p")] or [sauber(block.get_text())]
    return "\n".join(t for t in teile if t)


def bloecke_alt(seite):
    """Aufbau bis etwa 2023: je Absatz ein Paar aus div.rechts (Randnummer) und div.links (Text)."""
    for block in seite.select("div.entscheidung div.rechts, div.entscheidung div.links"):
        if "rechts" in block["class"]:
            yield "nummer", sauber(block.get_text())
        elif block.find(re.compile(r"^h\d$")):
            yield "ueberschrift", blocktext(block)
        elif block.find(class_="bs"):
            for zeile in [li for li in block.select("li") if not li.find_parent("li")] or block.select("p.bs") or [block]:
                yield "formel", blocktext(zeile)
        elif block.find(class_="st"):
            yield "unterschriften", ""
        else:
            yield "text", blocktext(block)


def bloecke_neu(seite):
    """Neuerer Aufbau: Abschnitte in div.c-decision, die Randnummer steht in p.is-anchor vor dem Text."""
    ohne = {"c-related", "c-decision__principles", "c-decision__rubrum", "c-decision__judges", "c-decision__prevention"}
    for abschnitt in seite.select("div.c-decision > *, li.c-decision__sondervotum"):
        klassen = set(abschnitt.get("class", []))
        if klassen & ohne or "c-decision__sondervota" in klassen:  # Sondervoten einzeln, siehe oben
            continue
        for block in abschnitt.find_all(["p", "h2", "h3", "h4", "h5", "h6", "blockquote", "ol", "ul", "table"]):
            if any(e.name in ("blockquote", "ol", "ul", "table") for e in
                   itertools.takewhile(lambda e: e is not abschnitt, block.parents)):
                continue  # steckt schon im umgebenden Block
            if "c-decision__judges" in block.get("class", []):
                continue
            if "is-anchor" in block.get("class", []):
                yield "nummer", sauber(block.get_text())
            elif "c-decision__tenor" in klassen:
                yield "formel", blocktext(block)
            elif re.fullmatch(r"h\d", block.name):
                yield "ueberschrift", blocktext(block)
            else:
                yield "text", blocktext(block)


def lies_entscheidung(html):
    """Liefert die amtliche Fundstelle und die Absätze als Liste (Randnummer, Text).

    Zeigt die Website keine Randnummern, werden die Absätze fortlaufend gezählt.
    Überschriften wie "A." oder "II." kommen wie im alten Datensatz vor den nächsten Absatz.
    """
    seite = BeautifulSoup(html, "html.parser")
    nummeriere_listen(seite)
    fundstelle = re.search(r"BVerfGE\s+(\d+)\s*,\s*(\d+)", " ".join(
        w.get_text(" ") for w in seite.select(".l-widget") if "amtlichen Sammlung" in w.get_text(" ")))
    fundstelle = f"BVerfGE {fundstelle[1]}, {fundstelle[2]}" if fundstelle else None

    neuer_aufbau = seite.select_one("div.c-decision") is not None
    bloecke = list(bloecke_neu(seite) if neuer_aufbau else bloecke_alt(seite))
    gezaehlt = not any(art == "nummer" and text.isdecimal() for art, text in bloecke)

    absaetze, formel, gliederung, randnummer = [], [], [], None
    in_gruenden = neuer_aufbau  # im alten Aufbau stehen Rubrum und Gründe im selben Abschnitt
    nach_unterschrift = False
    for art, text in bloecke:
        if art == "nummer":
            randnummer = text if text.isdecimal() else None
            nach_unterschrift = nach_unterschrift and not randnummer
        elif art == "unterschriften":
            nach_unterschrift = True
        elif not text:
            continue
        elif art == "ueberschrift":
            # Überschriften ohne Gliederungszeichen ("Gründe:") beginnen einen neuen Abschnitt.
            gliederung = gliederung + [text] if ist_gliederung(text) else []
            in_gruenden = in_gruenden or bool(gliederung) or IST_GRUENDE.fullmatch(text) is not None
        elif randnummer:
            absaetze.append((randnummer, " ".join(gliederung + [text])))
            gliederung, randnummer = [], None
        elif art == "formel" and not absaetze:
            formel.append(text)
        elif art == "formel" or IST_GRUENDE.fullmatch(text):
            continue
        elif gezaehlt and in_gruenden:
            absaetze.append((str(len(absaetze) + 1), " ".join(gliederung + [text])))
            gliederung = []
        elif absaetze and not nach_unterschrift:
            # Text ohne eigene Randnummer (etwa ein Zitat) gehört zum vorigen Absatz.
            absaetze[-1] = (absaetze[-1][0], absaetze[-1][1] + "\n" + text)
    if formel:
        absaetze.insert(0, ("Entscheidungsformel", "\n".join(formel)))
    return fundstelle, absaetze, gezaehlt


# ---------------------------------------------------------------- Metadaten zuweisen

def schluessel(text):
    """Nur Buchstaben und Ziffern: gleicht Unterschiede bei Strichen, Klammern und Leerzeichen aus."""
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text)).lower()


def aehnlichkeit(a, b):
    """Anteil gemeinsamer Wörter (0 bis 1)."""
    return 2 * sum((a & b).values()) / max(1, a.total() + b.total())


def ordne_zu(neu, alt):
    """Zu jedem neuen Absatz die Position des passenden alten Absatzes (oder None)."""
    alt_schluessel = [schluessel(t) for t in alt["Text"]]
    alt_woerter = [Counter(re.findall(r"\w+", t.lower())) for t in alt["Text"]]
    alt_nummern = list(alt["Randnummer"])
    ergebnis, frei, naechster = [], set(range(len(alt))), 0
    for nummer, text in neu:
        s, w = schluessel(text), Counter(re.findall(r"\w+", text.lower()))
        beste, bester_wert = None, 0.6
        for i in frei:
            if (nummer == "Entscheidungsformel") != (alt_nummern[i] == "Entscheidungsformel"):
                continue
            wert = 1.0 if alt_schluessel[i] == s else 0.99 * aehnlichkeit(w, alt_woerter[i])
            if alt_nummern[i] == nummer and len(alt_schluessel[i]) >= 20 and alt_schluessel[i] in s:
                wert = max(wert, 0.95)  # im alten Datensatz fehlen teils längere Zitate am Absatzende
            wert += 0.05 * (alt_nummern[i] == nummer) - 0.0005 * abs(i - naechster)
            if wert > bester_wert:
                beste, bester_wert = i, wert
        if beste is None and len(s) >= 20:  # anders zugeschnittener Absatz: Text steckt in einem alten
            enthalten = [i for i, a in enumerate(alt_schluessel) if s in a]
            ergebnis.append(min(enthalten, key=lambda i: abs(i - naechster), default=None))
            continue
        ergebnis.append(beste)
        if beste is not None:
            frei.discard(beste)
            naechster = beste + 1
    return ergebnis


def baue_zeilen(absaetze, alt, register):
    """Neue Texte mit den Metadaten der alten Zeilen. alt: alle Zeilen einer Entscheidung."""
    kopf, zeilen, gleiche, typ, richter = alt.iloc[0], [], 0, None, None
    treffer = ordne_zu(absaetze, alt)
    for (nummer, text), i in zip(absaetze, treffer):
        zeile = {s: kopf[s] for s in ["BVerfGE", "Titel", "Fundstelle"]}
        zeile["Datum"] = register.get("datum") or kopf["Datum"]
        zeile["Aktenzeichen"] = kopf["Aktenzeichen"] or register.get("aktenzeichen", "")
        zeile |= {"Randnummer": nummer, "Text": text, "Text-Embeddings": None}
        if i is not None:
            quelle = alt.iloc[i]
            zeile["Fundstelle_Seite"] = quelle["Fundstelle_Seite"]
            typ, richter = quelle["Typ"], quelle["Richter"]
            if schluessel(quelle["Text"]) == schluessel(text):  # gleicher Wortlaut -> gleicher Vektor
                zeile["Text-Embeddings"] = quelle["Text-Embeddings"]
                gleiche += 1
        else:  # keine Entsprechung: Seite unbekannt, Typ und Richter wie im Absatz davor
            zeile["Fundstelle_Seite"] = kopf["BVerfGE"]
        if nummer == "Entscheidungsformel":
            zeile["Typ"], zeile["Richter"] = ["Entscheidungsformel"], kopf["Richter"]
            typ = richter = None
        else:
            zeile["Typ"] = list(typ or ["Tatbestand"])
            zeile["Richter"] = list(kopf["Richter"] if richter is None else richter)
        zeilen.append(zeile)
    return zeilen, sum(t is not None for t in treffer), gleiche


def aufbereiten(args):
    NEU.mkdir(exist_ok=True)
    print("Lade alten Datensatz ...", flush=True)
    alt, spalten = lade_alt()
    status = lies_status()
    register = lade_register(Abrufer(PAUSE))
    gruppen = alt.groupby("BVerfGE", sort=False)
    geladen = [b for b in gruppen.groups if (HTML / f"{dateiname(b)}.html").exists()]
    if not geladen:
        sys.exit("Keine heruntergeladenen Entscheidungen gefunden. Zuerst: uv run python bverfg_scraper.py laden")

    zeilen, bericht, beginn, zaehler = [], [], time.monotonic(), Counter()
    for nr, bverfge in enumerate(geladen, 1):
        fall = gruppen.get_group(bverfge)
        amtlich = register.get(bverfge, {})
        fundstelle, absaetze, gezaehlt = lies_entscheidung((HTML / f"{dateiname(bverfge)}.html").read_text(encoding="utf-8"))
        eintrag = {"BVerfGE": bverfge, "Titel": fall["Titel"].iloc[0], "URL": amtlich.get("url"),
                   "Datum_alt": fall["Datum"].iloc[0], "Datum_neu": amtlich.get("datum") or fall["Datum"].iloc[0],
                   "Fundstelle_Website": fundstelle, "Absaetze_alt": len(fall), "Absaetze_neu": len(absaetze)}
        if not any(n != "Entscheidungsformel" for n, _ in absaetze):
            eintrag["Ergebnis"] = "ohne Absätze"
        elif fundstelle and fundstelle != bverfge:
            eintrag["Ergebnis"] = "andere Fundstelle"  # womöglich eine andere Entscheidung: nicht übernehmen
        else:
            neue, zugeordnet, gleiche = baue_zeilen(absaetze, fall, amtlich)
            zeilen += neue
            eintrag |= {"Ergebnis": "übernommen, Absätze gezählt" if gezaehlt else "übernommen", "zugeordnet": zugeordnet, "wortgleich": gleiche}
        bericht.append(eintrag)
        zaehler[eintrag["Ergebnis"]] += 1
        if nr % 25 == 0 or nr == len(geladen):
            zeige_fortschritt(nr, len(geladen), beginn, zaehler, bverfge)

    for bverfge in gruppen.groups.keys() - set(geladen):
        url = register.get(bverfge, {}).get("url")
        bericht.append({"BVerfGE": bverfge, "Titel": gruppen.get_group(bverfge)["Titel"].iloc[0], "URL": url,
                        "Ergebnis": status.get(bverfge, "noch nicht abgerufen").split(":")[0]
                        if url or bverfge in status else "im Register nicht verlinkt"})
    bericht = pd.DataFrame(bericht)
    bericht.to_csv(NEU / "bericht.csv", index=False, sep=";", encoding="utf-8-sig")
    if not zeilen:
        sys.exit("Keine Entscheidung übernommen, siehe data_neu/bericht.csv")

    neu = pd.DataFrame(zeilen)[["BVerfGE"] + spalten[1:]]
    neu.columns = spalten  # dieselben Spaltennamen wie im alten Datensatz
    groesse = -(-len(neu) // TEILE)
    for i in range(TEILE):
        neu.iloc[i * groesse:(i + 1) * groesse].reset_index(drop=True).to_pickle(NEU / f"bverfge_cases_part_{i + 1}.pkl")

    print("\n" + bericht["Ergebnis"].value_counts().to_string())
    print(f"\n{len(neu)} Absätze geschrieben nach {NEU}")
    print(f"  mit altem Absatz verknüpft (Seite, Typ, Richter): {bericht['zugeordnet'].sum() / len(neu):.1%}")
    print(f"  ohne Vektor in Text-Embeddings: {neu['Text-Embeddings'].isna().sum()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    befehle = parser.add_subparsers(dest="befehl", required=True)
    p = befehle.add_parser("laden", help="Entscheidungen herunterladen")
    p.add_argument("--ab-jahr", type=int, default=1951)
    p.add_argument("--bis-jahr", type=int, default=9999)
    p.add_argument("--limit", type=int, help="nur so viele Entscheidungen abrufen (zum Ausprobieren)")
    p.add_argument("--nur", nargs="+", metavar="FUNDSTELLE", help='z. B. --nur "BVerfGE 7, 198"')
    p.add_argument("--erneut", action="store_true", help="auch nicht gefundene Entscheidungen neu versuchen")
    p.add_argument("--ohne-link", action="store_true",
                   help="auch Entscheidungen probieren, die das Register nicht verlinkt (Adresse aus Datum und Aktenzeichen)")
    p.add_argument("--pause", type=float, default=PAUSE, help="Sekunden zwischen Abrufen (robots.txt: 30)")
    p.set_defaults(funktion=laden)
    p = befehle.add_parser("aufbereiten", help="HTML in Tabellen umwandeln und Metadaten zuweisen")
    p.set_defaults(funktion=aufbereiten)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        args.funktion(args)
    except KeyboardInterrupt:
        print("\nAbgebrochen. Ein neuer Start macht an derselben Stelle weiter.")


if __name__ == "__main__":
    main()
