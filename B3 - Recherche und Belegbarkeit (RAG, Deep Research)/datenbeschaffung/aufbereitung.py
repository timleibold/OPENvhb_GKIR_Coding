"""Schritt 3: heruntergeladene Entscheidungen lesen und absatzweise als Tabelle speichern.

Ändert sich der Aufbau der Website, genügt es, lies_entscheidung() anzupassen und bereite_auf()
zu wiederholen; neu laden muss man nichts.
"""

import itertools
import re
import time
import unicodedata
from collections import Counter

import pandas as pd
from bs4 import BeautifulSoup

from abruf import (HIER, LINKS, ORDNER, begruendung_urls, html_datei, lade_entscheidungen, lies_datum, lies_links, sauber,
                   zeige_fortschritt)
from korrekturen import (ABBILDUNGEN, FEHLENDE_ABSAETZE, GANZ_AUS_ALTDATEN, GEPRUEFT, REGISTER_STIMMT, SCHREIBWEISE,
                         UNVOLLSTAENDIGE_ABSAETZE, UNVOLLSTAENDIGE_FORMEL, berichtige, ergaenze_umlaute)
from vektorisierung import kennung, lade_vektoren

ALT = HIER.parent / "Archiv" / "data"      # alter Datensatz, Quelle der Zusatzmetadaten
DATENSATZ = ORDNER / "datensatz"            # Ergebnis
TEILE = 10
SPALTEN = ["Aktenzeichen", "Titel", "Datum", "Fundstelle", "Fundstelle_Seite", "Aktenzeichen",
           "Randnummer", "Typ", "Richter", "Text", "Text-Embeddings"]


# ---------------------------------------------------------------- Schritt 3: HTML lesen

GLIEDERUNG = re.compile(r"(?:[A-Z]|[IVX]+|\d+|[a-z]{1,3}|\(?(?:\d+|[a-z]{1,3})\))[.)]?")
IST_GRUENDE = re.compile(r"(?:G ?r ?ü ?n ?d ?e|T ?a ?t ?b ?e ?s ?t ?a ?n ?d) ?:?", re.IGNORECASE)
IST_NUMMER = re.compile(r"\d+(?: ?[-–] ?\d+)?")
IST_SONDERVOTUM = re.compile(r"(?:Abweichende (?:Meinung|Ansicht)|Sondervotum)", re.IGNORECASE)


def ist_gliederung(text):
    """True für reine Gliederungszeichen wie "A.", "II." oder "B. - I."."""
    teile = [t for t in re.split(r"[\s\-–]+", text) if t]
    return bool(teile) and len(text) <= 20 and all(GLIEDERUNG.fullmatch(t) for t in teile)


def rn_grenzen(randnummer):
    """"293-294" -> (293, 294); einzelne Absätze tragen auf der Website mehrere Randnummern."""
    zahlen = [int(z) for z in re.findall(r"\d+", randnummer)]
    return zahlen[0], zahlen[-1]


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
    bilder = {}  # Platzhalter -> Abschrift, sonst Bildbeschreibung
    for nr, bild in enumerate(block.find_all("img")):
        name = bild.get("src", "").split("?")[0].rsplit("/", 1)[-1]
        beschreibung = sauber(bild.get("alt") or "")
        bilder[f"@@{nr}@@"] = ABBILDUNGEN.get(name) or (f"[Abbildung: {beschreibung}]" if beschreibung else "[Abbildung]")
        bild.replace_with(f" @@{nr}@@ ")
    if block.name in ("table", "ol", "ul") or block.find(["table", "li"]):
        text = sauber(block.get_text(" "))
    else:
        teile = [sauber(p.get_text()) for p in block.find_all("p") if not p.find_parent("p")] or [sauber(block.get_text())]
        text = "\n".join(t for t in teile if t)
    if bilder:
        text = text.replace("[Die Tabelle kann durch Klicken vergrößert werden]", "")
        for platzhalter, abschrift in bilder.items():
            text = text.replace(platzhalter, abschrift)
        text = re.sub(r" +(?=[.)\n])|(?<=\() +", "", text).strip()
    return text


def bloecke_alt(seite):
    """Aufbau bis etwa 2023: je Absatz ein Paar aus div.rechts (Randnummer) und div.links (Text)."""
    ohne_formelklasse = not seite.select("div.entscheidung .bs")  # dann folgt die Formel auf "beschlossen:"
    in_formel = False
    for block in seite.select("div.entscheidung div.rechts, div.entscheidung div.links"):
        if "rechts" in block["class"]:
            nummer = sauber(block.get_text())
            in_formel = in_formel and not nummer
            yield "nummer", nummer
        elif ohne_formelklasse and block.find(class_="bf"):
            in_formel = True
            if rest := re.search(r"(?:beschlossen|erkannt|gefasst) ?:\s*(\S.{20,})", blocktext(block), flags=re.DOTALL):
                yield "formel", rest[1]
        elif in_formel and not block.find(class_="st") and not (
                ist_gliederung(sauber(block.get_text())) or IST_GRUENDE.fullmatch(sauber(block.get_text()))):
            yield "formel", blocktext(block)
        elif block.find(re.compile(r"^h\d$")):
            in_formel = False
            yield "ueberschrift", blocktext(block)
        elif block.find(class_="bs"):
            zeilen = [z for z in block.select("li, p.bs") if not z.find_parent("li")]
            for zeile in zeilen or [block]:
                yield "formel", blocktext(zeile)
        elif block.find(class_="st"):
            yield "unterschriften", "|".join(sauber(z.get_text()) for z in block.select("td.st") or [block])
        else:
            yield "text", blocktext(block)


def bloecke_neu(seite):
    """Neuerer Aufbau: Abschnitte in div.c-decision, die Randnummer steht in p.is-anchor vor dem Text."""
    ohne = {"c-related", "c-decision__principles", "c-decision__rubrum", "c-decision__prevention"}
    for abschnitt in seite.select("div.c-decision > *, li.c-decision__sondervotum"):
        klassen = set(abschnitt.get("class", []))
        if klassen & ohne or "c-decision__sondervota" in klassen:  # Sondervoten einzeln, siehe oben
            continue
        if "c-decision__judges" in klassen:
            yield "unterschriften", "|".join(sauber(z.get_text()) for z in abschnitt.select("li"))
            continue
        for block in abschnitt.find_all(["p", "h2", "h3", "h4", "h5", "h6", "blockquote", "ol", "ul", "table",
                                         "figure"]):
            if any(e.name in ("blockquote", "ol", "ul", "table", "figure") for e in
                   itertools.takewhile(lambda e: e is not abschnitt, block.parents)):
                continue  # steckt schon im umgebenden Block
            if "is-anchor" in block.get("class", []):
                yield "nummer", sauber(block.get_text())
            elif "c-decision__tenor" in klassen:
                yield "formel", blocktext(block)
            elif re.fullmatch(r"h\d", block.name):
                yield "ueberschrift", blocktext(block)
            else:
                yield "text", blocktext(block)


# Schreibfehler auf der Website
NAMEN = {"Bro": "Broß", "Khling": "Kühling", "Hmig": "Hömig", "Lübbe-Woff": "Lübbe-Wolff", "Gerhard": "Gerhardt",
         "Herrmanns": "Hermanns", "Steine": "Steiner", "Hentschel": "Henschel", "Kessal-Wulff": "Kessal-Wulf",
         "Jäger": "Jaeger", "Leuser": "Leusser"}


def namen(text):
    """"Präsident Papier, Di Fabio und Hömig" -> ["Papier", "Di Fabio", "Hömig"]"""
    text = re.sub(r"\b(?:Dr|h|c|Prof)\.\s*|\b(?:Frau|Herr)\s", "", text)
    text = re.sub(r"(?<=\w)- (?=[A-ZÄÖÜ])", "-", text)
    text = re.sub(r"\bBVR(?:in)?\b|\bBundesverfassungsrichter(?:in)?\b", ",", text)
    text = re.sub(r"\b(?:[Dd]ie|[Dd]er|des|den|Vize)?\s*(?:Vizepräsident|Präsident|Richter)(?:innen|in|en|s|n)?\b", ",", text)
    teile = re.split(r"[|,;]|\bund\b|\bsowie\b", text)
    teile = [re.split(r"\s(?:ist|wegen|an der)\s", sauber(t))[0] for t in teile]  # "Haas ist gehindert"
    treffer = [NAMEN.get(n, n) for n in (t.strip(" .-") for t in teile) if re.match(r"[A-ZÄÖÜ]", n) and len(n) < 40]
    return list(dict.fromkeys(treffer))


def lies_entscheidung(html):
    """Liest eine Entscheidungsseite. Jeder Absatz ist ein Dict mit Randnummer, Text, Typ und Richter.

    Überschriften wie "A." oder "II." kommen wie im alten Datensatz vor den nächsten Absatz.
    Zeigt die Website keine Randnummern, werden die Absätze fortlaufend gezählt.
    """
    seite = BeautifulSoup(html, "html.parser")
    nummeriere_listen(seite)
    angaben = " ".join(sauber(w.get_text(" ")) for w in seite.select(".l-widget"))
    fundstelle = re.search(r"amtlichen Sammlung:? BVerfGE (\d+) ?, ?(\d+)", angaben)
    tag = re.search(r"ECLI:DE:BVerfG:\d{4}:[a-z]+(\d{4})(\d\d)(\d\d)", angaben, flags=re.IGNORECASE)
    beschluss = " ".join(sauber(b.get_text(" ")) for b in seite.select(".bf, .c-decision__rubrum"))
    kopf = seite.select_one('meta[name="title"]')
    bis = re.search(r"Rn\. ?\(?1 ?[-–] ?(\d+)", angaben)

    neuer_aufbau = seite.select_one("div.c-decision") is not None
    bloecke = list(bloecke_neu(seite) if neuer_aufbau else bloecke_alt(seite))
    gezaehlt = not any(art == "nummer" and IST_NUMMER.fullmatch(text) for art, text in bloecke)

    absaetze, formel, gliederung, randnummer, richter = [], [], [], None, []
    rubrum = namen("|".join(sauber(p.get_text(" ")) for p in seite.select("p.rr2")))  # falls Unterschriften fehlen
    in_gruenden = neuer_aufbau  # im alten Aufbau stehen Rubrum und Gründe im selben Abschnitt
    nach_unterschrift, sondervotum = False, None
    folge, stelle = None, 0  # oberste Gliederungsebene: A, B, C ... oder I, II, III ...

    def neuer_absatz(nummer, text):
        nonlocal folge, stelle
        if sondervotum is not None:
            typ = "Sondervotum"
        else:
            # Der erste Hauptteil enthält den Sachverhalt, die weiteren die Entscheidungsgründe.
            if folge is None and (erste := re.match(r"(A|I)\.\s", text)):
                folge = list("ABCDEFGHJK") if erste[1] == "A" else ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
            elif folge and stelle + 1 < len(folge) and re.match(rf"{folge[stelle + 1]}\.\s", text):
                stelle += 1
            typ = "Tatbestand" if folge and stelle == 0 else "Entscheidungsgründe"
        absaetze.append({"Randnummer": nummer, "Text": text, "Typ": [typ], "Richter": sondervotum or richter})

    # Textblöcke seit der letzten Randnummer, nachgetragene Nummern, alle Nummern der Website
    ohne_nummer, ergaenzt, gelesen = [], [], set()
    nummer_an_ueberschrift = False

    def zusammen(davor, text):
        return " ".join(davor + [text]).replace("\n ", "\n")

    def ordne_bloecke_ein(naechste=None):
        """Blöcke ohne Randnummer: Passen sie genau in eine Lücke der Zählung, fehlt auf der Website nur
        die Zahl am Rand. Sonst (etwa bei Zitaten) gehören sie zum vorigen Absatz."""
        nonlocal gliederung
        letzte = absaetze[-1]["Randnummer"] if absaetze else ""
        if naechste and letzte and ohne_nummer and (
                rn_grenzen(naechste)[0] - rn_grenzen(letzte)[1] - 1 == len(ohne_nummer)):
            for nr, (davor, text) in enumerate(ohne_nummer, rn_grenzen(letzte)[1] + 1):
                neuer_absatz(str(nr), zusammen(davor, text))
                ergaenzt.append(nr)
        else:
            for davor, text in ohne_nummer:
                absaetze[-1]["Text"] += "\n" + text
                gliederung = davor + gliederung
        ohne_nummer.clear()

    for art, text in bloecke:
        if art == "nummer":
            # Steht die Nummer an einer Überschrift, gilt sie für den nächsten Text ohne eigene Nummer.
            if IST_NUMMER.fullmatch(text):
                von, bis_nr = rn_grenzen(text)
                # "117" an der Überschrift "II.", "118" am Text danach: Der Absatz trägt beide Nummern.
                if randnummer and nummer_an_ueberschrift and rn_grenzen(randnummer)[1] + 1 == von:
                    von = rn_grenzen(randnummer)[0]
                randnummer, nummer_an_ueberschrift = str(von) if von == bis_nr else f"{von}-{bis_nr}", False
                gelesen.update(range(von, bis_nr + 1))
                ordne_bloecke_ein(randnummer)
            continue
        if art == "unterschriften":
            if sondervotum is None:
                richter[:] = richter or namen(text)
            nach_unterschrift, randnummer = True, None
            continue
        if not text:
            continue
        if (not randnummer or art == "ueberschrift") and in_gruenden and absaetze and IST_SONDERVOTUM.match(text):
            ordne_bloecke_ein()
            richter[:] = richter or rubrum
            verfasser = re.search(r"\b(?:Vizepräsident|Präsident|Richter)\w*\s(.+?)(?:\bzu[mr]?\b|\bvom\b|$)", sauber(text))
            if verfasser or sondervotum is None:  # sonst zweite Überschrift desselben Sondervotums
                sondervotum = namen(verfasser[1]) if verfasser else []
            gliederung, nach_unterschrift = [], True
            nummer_an_ueberschrift = randnummer is not None
        elif art == "ueberschrift":
            nummer_an_ueberschrift = randnummer is not None
            # Zwischenüberschriften kommen vor den nächsten Absatz, "Gründe:" beginnt einen neuen Abschnitt.
            if ist_gliederung(text):
                gliederung = gliederung + [text]
            elif in_gruenden and not nach_unterschrift and not IST_GRUENDE.fullmatch(text):
                gliederung = gliederung + [text + "\n"]
            else:
                gliederung = []
            in_gruenden = in_gruenden or bool(gliederung) or IST_GRUENDE.fullmatch(text) is not None
        elif randnummer:
            neuer_absatz(randnummer, zusammen(gliederung, text))
            gliederung, randnummer, nach_unterschrift, in_gruenden = [], None, False, True
        elif art == "formel" and not absaetze:
            formel.append(text)
        elif art == "formel" and formel:  # Nachsatz, etwa die Festsetzung des Gegenstandswerts
            formel.append(text)
        elif art == "formel" or IST_GRUENDE.fullmatch(text):
            continue
        elif gezaehlt and in_gruenden:
            neuer_absatz(str(len(absaetze) + 1), zusammen(gliederung, text))
            gliederung = []
        elif absaetze and not nach_unterschrift:
            ohne_nummer.append((gliederung, text))
            gliederung = []
    if absaetze:
        ordne_bloecke_ein()
    richter[:] = richter or rubrum
    anzahl = sum(a["Typ"] != ["Sondervotum"] for a in absaetze)
    votum = max([rn_grenzen(a["Randnummer"])[1] for a in absaetze if a["Typ"] == ["Sondervotum"]], default=None)
    if formel:
        absaetze.insert(0, {"Randnummer": "Entscheidungsformel", "Text": "\n".join(formel),
                            "Typ": ["Entscheidungsformel"], "Richter": richter})
    return {"absaetze": absaetze, "gezaehlt": gezaehlt, "aufbau": "neu" if neuer_aufbau else "alt",
            "fundstelle": f"BVerfGE {fundstelle[1]}, {fundstelle[2]}" if fundstelle else None,
            "rn_bis": int(bis[1]) if bis else None, "anzahl": anzahl, "votum": votum, "ergaenzt": ergaenzt,
            "gelesen": gelesen, "daten": [f"{tag[3]}.{tag[2]}.{tag[1]}" if tag else "",
                                          lies_datum(kopf["content"]) if kopf else "",
                                          lies_datum(re.split(r"\bam ", beschluss)[-1])]}


# ---------------------------------------------------------------- Metadaten aus dem alten Datensatz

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
    stellen = {}
    for i, s in enumerate(alt_schluessel):
        stellen.setdefault(s, []).append(i)
    ergebnis, frei, naechster = [], set(range(len(alt))), 0
    for nummer, text in neu:
        nummer = nummer.split("-")[-1]
        s, w = schluessel(text), Counter(re.findall(r"\w+", text.lower()))
        beste, bester_wert = None, 0.6
        gleiche = [i for i in stellen.get(s, []) if i in frei]  # wortgleiche Absätze ohne weiteren Vergleich
        for i in gleiche or frei:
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


def lade_alt():
    """Alter Datensatz, nach Entscheidung gruppiert. Seine erste Spalte "Aktenzeichen" ist die Fundstelle."""
    dateien = [ALT / f"bverfge_cases_part_{i}.pkl" for i in range(1, TEILE + 1)]
    if not all(d.exists() for d in dateien):
        print("Alter Datensatz nicht gefunden, es werden nur amtliche Metadaten verwendet.")
        return {}
    df = pd.concat([pd.read_pickle(d) for d in dateien], ignore_index=True)
    df.columns = ["BVerfGE"] + list(df.columns[1:])
    return {name: gruppe.reset_index(drop=True) for name, gruppe in df.groupby("BVerfGE", sort=False)}


def verfahren(text):
    """"2 BvE 4 und 5/20" -> {"4/20", "5/20"}"""
    gruppen = re.findall(r"((?:\d+\s*(?:,|und|bis|-)\s*)*\d+)/(\d\d)", text)
    return {f"{int(nr)}/{jahr}" for nummern, jahr in gruppen for nr in re.findall(r"\d+", nummern)}


def waehle_fundstelle(seite, fall, alt, vergeben):
    """Weichen Seite und Register ab, entscheidet der alte Datensatz, sonst die Entscheidungsseite."""
    register = fall["BVerfGE"]
    if not seite or seite == register or register in REGISTER_STIMMT:
        return register
    if seite not in alt and register in alt and verfahren(fall["Aktenzeichen"]) & verfahren(alt[register]["Aktenzeichen"].iloc[0]):
        return register
    return register if seite in vergeben else seite


def passende_altzeilen(alt, aktenzeichen):
    """Einzelne Fundstellen mischen im alten Datensatz zwei Entscheidungen; es zählt das Aktenzeichen."""
    if alt is None:
        return None
    gleich = alt["Aktenzeichen"].map(lambda a: bool(verfahren(a) & verfahren(aktenzeichen)))
    return alt[gleich].reset_index(drop=True) if gleich.any() else alt


def baue_zeilen(fall, fundstelle, absaetze, alt):
    """Zeilen des Datensatzes. alt: Zeilen derselben Entscheidung im alten Datensatz oder None."""
    alt = passende_altzeilen(alt, fall["Aktenzeichen"])
    treffer = ordne_zu([(a["Randnummer"], a["Text"]) for a in absaetze], alt) if alt is not None else [None] * len(absaetze)
    if alt is not None and not verfahren(alt["Aktenzeichen"].iloc[0]) & verfahren(fall["Aktenzeichen"]) and (
            sum(t is not None for t in treffer) < len(absaetze) / 2):  # gleiche Fundstelle, andere Entscheidung
        alt, treffer = None, [None] * len(absaetze)
    titel = alt["Titel"].iloc[0] if alt is not None else fall["Bezeichnung"]
    zeilen, gleiche = [], 0
    for absatz, i in zip(absaetze, treffer):
        zeile = {"BVerfGE": fundstelle, "Titel": titel, "Datum": fall["Datum"], "Fundstelle": f"{fundstelle} - {titel}",
                 "Fundstelle_Seite": fundstelle, "Aktenzeichen": fall["Aktenzeichen"], "Text-Embeddings": None} | absatz
        if i is not None:
            quelle = alt.iloc[i]
            zeile["Fundstelle_Seite"] = quelle["Fundstelle_Seite"]
            zeile["Typ"] = list(quelle["Typ"])
            if schluessel(quelle["Text"]) == schluessel(absatz["Text"]):  # gleicher Wortlaut -> gleicher Vektor
                zeile["Text-Embeddings"] = quelle["Text-Embeddings"]
                gleiche += 1
        zeile["Richter"] = list(zeile["Richter"]) or (list(alt["Richter"].iloc[0]) if alt is not None else [])
        zeilen.append(zeile)
    return zeilen, sum(t is not None for t in treffer), gleiche


def zahlenreihe(nummern):
    """[1, 2, 3, 7] -> "1-3, 7" """
    reihen = []
    for nr in sorted(nummern):
        if reihen and nr == reihen[-1][1] + 1:
            reihen[-1][1] = nr
        else:
            reihen.append([nr, nr])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in reihen)


def erlaeutere(ergebnis):
    """Besonderheiten, die schon richtig verarbeitet sind."""
    anmerkungen = []
    if ergebnis["ergaenzt"]:
        anmerkungen.append("auf der Website fehlende Randnummern ergänzt: " + zahlenreihe(ergebnis["ergaenzt"]))
    if not ergebnis["anzahl"] and ergebnis["absaetze"]:
        anmerkungen.append("Entscheidung besteht nur aus der Entscheidungsformel")
    return anmerkungen


def ergaenze_aus_alt(fundstelle, absaetze, alt):
    """Fügt Absätze ein, die auf der Website ganz fehlen. Liefert die ergänzten Nummern."""
    ergaenzt = []
    for nummer in FEHLENDE_ABSAETZE.get(fundstelle, []) if alt is not None else []:
        quelle = alt[alt["Randnummer"] == nummer].iloc[0]
        ziel = 0 if nummer == "Entscheidungsformel" else next(
            i for i, a in enumerate(absaetze) if a["Randnummer"] != "Entscheidungsformel" and rn_grenzen(a["Randnummer"])[0] > int(nummer))
        absaetze.insert(ziel, {"Randnummer": nummer, "Text": quelle["Text"], "Typ": list(quelle["Typ"]),
                               "Richter": absaetze[0]["Richter"]})
        ergaenzt.append(nummer)
    if alt is not None and fundstelle in UNVOLLSTAENDIGE_ABSAETZE:
        nummer, quellen = UNVOLLSTAENDIGE_ABSAETZE[fundstelle]
        absatz = next(a for a in absaetze if a["Randnummer"] == nummer)
        absatz["Text"] = "\n".join([absatz["Text"], *(alt["Text"][alt["Randnummer"] == q].iloc[0] for q in quellen)])
        ergaenzt.append(f"Teil von {nummer}")
    if alt is not None and fundstelle in UNVOLLSTAENDIGE_FORMEL:
        absaetze[0]["Text"] = alt["Text"][alt["Randnummer"] == "Entscheidungsformel"].iloc[0]
        ergaenzt.append("Teil der Entscheidungsformel")
    return ergaenzt


def pruefe(ergebnis):
    """Offene Auffälligkeiten einer gelesenen Entscheidung, leer wenn alles stimmt."""
    hinweise = []
    grenzen = [rn_grenzen(a["Randnummer"]) for a in ergebnis["absaetze"] if a["Randnummer"] != "Entscheidungsformel"]
    nummern = {nr for von, bis in grenzen for nr in range(von, bis + 1)}
    if ergebnis["gezaehlt"] and nummern:
        hinweise.append("keine Randnummern auf der Website, Absätze gezählt")
    elif nummern and ergebnis["rn_bis"] and ergebnis["rn_bis"] not in (
            max(nummern), ergebnis["anzahl"], len(grenzen), ergebnis["votum"]):  # teils nennt die Seite nur das Sondervotum
        hinweise.append(f"Randnummern bis {max(nummern)} gelesen, laut Website bis {ergebnis['rn_bis']}")
    if nur_ueberschrift := ergebnis["gelesen"] - nummern:
        hinweise.append("Randnummer steht nur an einer Überschrift: " + zahlenreihe(nur_ueberschrift))
    if nummern and (fehlt := set(range(1, max(nummern) + 1)) - nummern - ergebnis["gelesen"]):
        hinweise.append("Randnummer fehlt auf der Website: " + zahlenreihe(fehlt))
    # Ein Neubeginn bei 1 ist ein gesondert gezähltes Sondervotum.
    if any(b[0] <= a[1] and b[0] != 1 for a, b in zip(grenzen, grenzen[1:])):
        hinweise.append("Reihenfolge der Randnummern auffällig")
    if not any(a["Randnummer"] == "Entscheidungsformel" for a in ergebnis["absaetze"]):
        hinweise.append("keine Entscheidungsformel erkannt")
    return hinweise


def bereite_auf(mit_altdaten=True):
    """Schritt 3: geladene Entscheidungen in Tabellen umwandeln und speichern. Liefert (Datensatz, Bericht).

    mit_altdaten=False übernimmt nichts aus dem alten Datensatz, nur amtliche Angaben.
    """
    DATENSATZ.mkdir(parents=True, exist_ok=True)
    print("Lade alten Datensatz ..." if mit_altdaten else "Nur amtliche Metadaten.", flush=True)
    alt = lade_alt() if mit_altdaten else {}
    faelle = lies_links()
    geladen = [f for f in faelle if html_datei(f["URL"]).exists() or f["BVerfGE"] in GANZ_AUS_ALTDATEN and f["BVerfGE"] in alt]
    if not geladen:
        raise RuntimeError("Noch keine Entscheidungen geladen. Zuerst: lade_entscheidungen()")
    register = {f["BVerfGE"]: f for f in pd.read_csv(LINKS, sep=";", dtype=str, encoding="utf-8-sig").fillna("").to_dict("records")}
    vergeben = {f["BVerfGE"] for f in faelle}

    zeilen, bericht, zaehler, beginn = [], [], Counter(), time.monotonic()
    for nr, fall in enumerate(geladen, 1):
        if not html_datei(fall["URL"]).exists():
            quelle = alt[fall["BVerfGE"]]
            zeilen += [z | {"Datum": fall["Datum"], "Aktenzeichen": fall["Aktenzeichen"], "Typ": list(z["Typ"]),
                            "Richter": GANZ_AUS_ALTDATEN[fall["BVerfGE"]]} for z in quelle.to_dict("records")]
            zaehler["übernommen"] += 1
            bericht.append({"BVerfGE": fall["BVerfGE"], "Bezeichnung": fall["Bezeichnung"], "URL": fall["URL"], "Aufbau": "",
                            "Absaetze": len(quelle), "Ergebnis": "übernommen", "im_alten_Datensatz": True,
                            "zugeordnet": len(quelle), "wortgleich": len(quelle), "Hinweise": "",
                            "Anmerkungen": "deutscher Text aus dem alten Datensatz, auf der Website nur auf Englisch"})
            continue
        ergebnis = lies_entscheidung(html_datei(fall["URL"]).read_text(encoding="utf-8"))
        for url in begruendung_urls(fall["URL"]):
            if html_datei(url).exists():  # Begründung auf eigener Seite, siehe abruf.lade_begruendung()
                haupt = ergebnis
                ergebnis = lies_entscheidung(html_datei(url).read_text(encoding="utf-8")) | {"fundstelle": haupt["fundstelle"]}
                if ergebnis["absaetze"][0]["Randnummer"] != "Entscheidungsformel":
                    ergebnis["absaetze"][:0] = [a for a in haupt["absaetze"] if a["Randnummer"] == "Entscheidungsformel"]
        fundstelle = waehle_fundstelle(ergebnis["fundstelle"], fall, alt, vergeben)
        anmerkungen = erlaeutere(ergebnis)
        if berichtigung := berichtige(fundstelle, ergebnis["absaetze"]):
            anmerkungen.append(berichtigung)
        if ergaenzt := ergaenze_aus_alt(fundstelle, ergebnis["absaetze"], alt.get(fundstelle)):
            anmerkungen.append("fehlt auf der Website, aus dem alten Datensatz ergänzt: " + ", ".join(ergaenzt))
        if fundstelle in SCHREIBWEISE:
            ergaenze_umlaute(ergebnis["absaetze"], SCHREIBWEISE[fundstelle] + (
                list(alt[fundstelle]["Text"]) if fundstelle in alt else []))
            anmerkungen.append("auf der Website fehlen alle Umlaute und §, wiederhergestellt")
        hinweise = pruefe(ergebnis)
        if hinweise and fundstelle in GEPRUEFT:
            anmerkungen.append(GEPRUEFT[fundstelle])
            hinweise = []
        if fundstelle != fall["BVerfGE"]:
            anmerkungen.append(f"Register nennt {fall['BVerfGE']}")
            if fundstelle in register:  # Link steht in der falschen Zeile des Registers
                fall = register[fundstelle] | {"URL": fall["URL"]}
        elif ergebnis["fundstelle"] and ergebnis["fundstelle"] != fundstelle:
            anmerkungen.append(f"Entscheidungsseite nennt {ergebnis['fundstelle']}")
        # Datum: Mehrheit aus ECLI, Seitentitel, Register und altem Datensatz, bei Gleichstand das ECLI
        daten = [*ergebnis["daten"], fall["Datum"], alt[fundstelle]["Datum"].iloc[0] if fundstelle in alt else ""]
        datum = Counter(d for d in daten if d).most_common(1)[0][0]
        if datum != fall["Datum"]:
            anmerkungen.append(f"Register nennt {fall['Datum']}, tatsächlich {datum}")
            fall = fall | {"Datum": datum}
        eintrag = {"BVerfGE": fundstelle, "Bezeichnung": fall["Bezeichnung"], "URL": fall["URL"],
                   "Aufbau": ergebnis["aufbau"], "Absaetze": len(ergebnis["absaetze"])}
        if ergebnis["absaetze"]:
            neue, zugeordnet, gleiche = baue_zeilen(fall, fundstelle, ergebnis["absaetze"], alt.get(fundstelle))
            zeilen += neue
            eintrag |= {"Ergebnis": "übernommen", "im_alten_Datensatz": fundstelle in alt,
                        "zugeordnet": zugeordnet, "wortgleich": gleiche}
        else:
            eintrag["Ergebnis"] = "nicht lesbar"  # neuer Seitenaufbau? HTML ansehen, lies_entscheidung() ergänzen
        eintrag |= {"Hinweise": "; ".join(hinweise), "Anmerkungen": "; ".join(anmerkungen)}
        bericht.append(eintrag)
        zaehler[eintrag["Ergebnis"]] += 1
        if nr % 25 == 0 or nr == len(geladen):
            zeige_fortschritt(nr, len(geladen), beginn, zaehler, fundstelle)
    bericht = pd.DataFrame(bericht)
    bericht.to_csv(DATENSATZ / "bericht.csv", index=False, sep=";", encoding="utf-8-sig")
    if not zeilen:
        raise RuntimeError(f"Keine Entscheidung lesbar, siehe {DATENSATZ / 'bericht.csv'}")

    neu = pd.DataFrame(zeilen)[["BVerfGE"] + SPALTEN[1:]]
    vektoren = lade_vektoren()  # schon berechnete Vektoren wieder einsetzen
    neu["Text-Embeddings"] = pd.Series([v if v is not None else vektoren.get(kennung(titel, text)) for titel, text, v in
                                        zip(neu["Titel"], neu["Text"], neu["Text-Embeddings"])], dtype=object)
    neu.columns = SPALTEN  # wie im alten Datensatz heißt auch die Fundstellen-Spalte "Aktenzeichen"
    groesse = -(-len(neu) // TEILE)
    for i in range(TEILE):
        teil = neu.iloc[i * groesse:(i + 1) * groesse].reset_index(drop=True)
        teil.to_pickle(DATENSATZ / f"bverfge_cases_part_{i + 1}.pkl")
    print(f"\n{len(geladen)} von {len(faelle)} Entscheidungen geladen, {zaehler['übernommen']} übernommen, "
          f"{(bericht['Hinweise'] != '').sum()} mit offenen Hinweisen, "
          f"{(bericht['Anmerkungen'] != '').sum()} mit Anmerkungen")
    print(f"{len(neu)} Absätze geschrieben nach {DATENSATZ}")
    print(f"  mit Seite aus dem alten Datensatz: {int(bericht.get('zugeordnet', pd.Series([0])).sum())}")
    print(f"  ohne Vektor in Text-Embeddings: {neu['Text-Embeddings'].isna().sum()}")
    return neu.set_axis(["BVerfGE"] + SPALTEN[1:], axis=1), bericht


def teste(anzahl=3):
    """Lädt wenige Entscheidungen, liest alles bisher Geladene ein und liefert (Datensatz, Bericht)."""
    lade_entscheidungen(stichprobe=anzahl)
    return bereite_auf()
