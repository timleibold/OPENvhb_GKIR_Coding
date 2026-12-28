"""Einzeln geprüfte Korrekturen: Stellen, an denen die Website selbst Lücken oder Zählfehler hat.

Die Abschriften der Abbildungen (Tabellen und Formeln, die die Website nur als Bild zeigt) stehen in abbildungen.json.
"""

import difflib
import json
import re

from abruf import HIER

ABBILDUNGEN = json.loads((HIER / "abbildungen.json").read_text(encoding="utf-8"))

# Text fehlt auf der Website ganz; er kommt aus dem alten Datensatz (nur bei mit_altdaten=True).
FEHLENDE_ABSAETZE = {
    "BVerfGE 97, 228": ["32"],
    "BVerfGE 98, 70": ["6"],
    "BVerfGE 99, 1": ["77"],
    "BVerfGE 100, 226": ["Entscheidungsformel"],
}

# Teile eines Absatzes fehlen: Nummer -> Nummern im alten Datensatz, die angehängt werden.
UNVOLLSTAENDIGE_ABSAETZE = {
    "BVerfGE 6, 32": ("21", ["19", "20"]),
    "BVerfGE 10, 59": ("15", ["16", "17", "18"]),
}
# Auf der Website fehlt ein Teil der Entscheidungsformel, sie wird ganz aus dem alten Datensatz übernommen.
UNVOLLSTAENDIGE_FORMEL = {"BVerfGE 105, 365", "BVerfGE 121, 317"}

# Auf der Website fehlen alle Umlaute, ß und § ("Beschwerdefhrer"). umlaute.json enthält die richtige Schreibweise
# von E 100, 209 und der Entscheidungsformel von E 103, 225; deren Gründe werden am alten Datensatz abgeglichen.
SCHREIBWEISE = json.loads((HIER / "umlaute.json").read_text(encoding="utf-8"))

# Die Angabe im Register stimmt, die auf der Entscheidungsseite nicht (so zitiert auch das Gericht selbst).
REGISTER_STIMMT = {"BVerfGE 124, 25"}

# Die deutsche Fassung ist auf der Website nicht abrufbar (nur eine englische Übersetzung).
GANZ_AUS_ALTDATEN = {"BVerfGE 34, 269": ["Benda", "Ritterspach", "Haager", "Rupp-v. Brünneck", "Böhmer", "Faller",
                                         "Brox", "Simon"]}  # Richter, im alten Datensatz unsauber getrennt

# Geprüft, alles in Ordnung: Erklärung für den Bericht.
GEPRUEFT = {
    "BVerfGE 62, 1": "Nummer 250 steht auf der Website an einem leeren Absatz, es fehlt kein Text",
    "BVerfGE 97, 271": "Nummer 55 ist auf der Website nicht vergeben, es fehlt kein Text",
    "BVerfGE 97, 298": "Nummer 78 steht auf der Website bei den Unterschriften, es fehlt kein Text",
    "BVerfGE 104, 305": "Beschluss mit Einigungsvorschlag, hat keine Entscheidungsformel",
    "BVerfGE 107, 104": "Nummer 22 ist auf der Website nicht vergeben, es fehlt kein Text",
    "BVerfGE 114, 1": "Zählung mit dem alten Datensatz abgeglichen",
    "BVerfGE 114, 73": "Zählung mit dem alten Datensatz abgeglichen",
    "BVerfGE 138, 397": "Hinweisbeschluss, hat keine Entscheidungsformel",
    "BVerfGE 155, 1": "Text endet auf der Website bei Randnummer 183, die Angabe im Zitiervorschlag ist falsch",
    "BVerfGE 171, 177": "Text endet auf der Website bei Randnummer 128, die Angabe im Zitiervorschlag ist falsch",
}


def verbinde(absaetze, i):
    """Hängt Absatz i an den vorigen an."""
    absaetze[i - 1]["Text"] += "\n" + absaetze[i]["Text"]
    del absaetze[i]


def teile(absaetze, i, stelle, nummern):
    """Teilt Absatz i an der Textstelle in zwei Absätze mit den beiden Nummern."""
    text = absaetze[i]["Text"]
    schnitt = text.index(stelle)
    absaetze[i:i + 1] = [absaetze[i] | {"Randnummer": nummern[0], "Text": text[:schnitt].strip()},
                         absaetze[i] | {"Randnummer": nummern[1], "Text": text[schnitt:].strip()}]


def berichtige(fundstelle, absaetze):
    """Zählfehler der Website berichtigen. Ändert absaetze, liefert eine Anmerkung oder None."""
    def ort(nummer, letzter=False):
        orte = [i for i, a in enumerate(absaetze) if a["Randnummer"] == nummer]
        return orte[-1 if letzter else 0]

    if fundstelle == "BVerfGE 7, 198":
        verbinde(absaetze, ort("67", letzter=True))
        return "Randnummer 67 steht auf der Website zweimal, zusammengefasst"
    if fundstelle == "BVerfGE 99, 1":
        verbinde(absaetze, ort("67") + 1)
        return "falsche Randnummer 62 nach 67 gehört zu Randnummer 67"
    if fundstelle == "BVerfGE 97, 228":
        absatz = absaetze[ort("33")]
        absatz["Text"] = absatz["Text"].removeprefix("II. ")  # "II." gehört zur ergänzten Randnummer 32
        return None
    if fundstelle == "BVerfGE 110, 412":
        absatz = absaetze[ort("62")]
        absatz["Text"] = "II. " + absatz["Text"].removeprefix("61\n")
        teile(absaetze, ort("62"), "1. Der allgemeine Gleichheitssatz", ("61", "62"))
        return "Randnummern 61 und 62 auf der Website vermengt, getrennt erfasst"
    if fundstelle == "BVerfGE 139, 321":
        teile(absaetze, ort("107"), "Spätestens die Umwälzungen", ("106", "107"))
        return "Randnummer 106 fehlt auf der Website, Absatz ist getrennt erfasst"
    if fundstelle == "BVerfGE 162, 1":
        teile(absaetze, ort("24"), "Die in Art. 15 BayVSG enthaltenen", ("24", "25"))
        return "Randnummer 25 fehlt auf der Website, Absatz ist getrennt erfasst"
    return None


def ergaenze_umlaute(absaetze, vorlage):
    """Stellt Umlaute, ß und § wieder her. Der Wortlaut bleibt der der Website, die Vorlage liefert nur die Schreibweise."""
    def ohne(wort):
        return re.sub("[äöüÄÖÜß]", "", wort)

    stuecke = [re.findall(r"\w+|\W+", a["Text"]) for a in absaetze]
    orte = [(i, j) for i, s in enumerate(stuecke) for j, wort in enumerate(s) if wort[0].isalnum()]
    alte = [paar for text in vorlage for paar in re.findall(r"(§*)\s*(\w+)", text)]  # ("§§", "84")
    abgleich = difflib.SequenceMatcher(None, [stuecke[i][j] for i, j in orte], [ohne(wort) for _, wort in alte], autojunk=False)
    for a, b, laenge in abgleich.get_matching_blocks():
        for k in range(laenge):
            i, j = orte[a + k]
            zeichen, wort = alte[b + k]
            stuecke[i][j] = f"{zeichen} {wort}" if zeichen else wort
    for absatz, s in zip(absaetze, stuecke):
        absatz["Text"] = "".join(s).replace("Sozialleistungstrger", "Sozialleistungsträger")
