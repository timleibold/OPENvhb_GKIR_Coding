"""Schritt 4: fehlende Vektoren mit Gemini berechnen.

Modell, Vektorlänge und Textform sind dieselben wie beim alten Datensatz, damit alte und neue Vektoren
vergleichbar bleiben und B3.10 unverändert funktioniert. Jeder berechnete Vektor landet in
daten/vektoren.pkl; ein abgebrochener Lauf macht dort weiter, und bereite_auf() setzt sie wieder ein.
"""

import hashlib
import os
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

from abruf import HIER, ORDNER, zeige_fortschritt

MODELL = "gemini-embedding-2"
DIMENSIONEN = 768
BLOCKGROESSE = 100                          # Absätze pro Anfrage
GLEICHZEITIG = 4                            # Anfragen gleichzeitig
VEKTOREN = ORDNER / "vektoren.pkl"
TEILE = [ORDNER / "datensatz" / f"bverfge_cases_part_{i}.pkl" for i in range(1, 11)]


def eingabe(titel, text):
    """Text, wie ihn das Modell bekommt; das Präfix kennzeichnet ihn als Dokument für die Suche."""
    return f"title: {titel} | text: {text}"


def kennung(titel, text):
    return hashlib.sha1(eingabe(titel, text).encode("utf-8")).hexdigest()


def lade_vektoren():
    """Bereits berechnete Vektoren: Kennung -> Vektor."""
    return pd.read_pickle(VEKTOREN) if VEKTOREN.exists() else {}


def speichere_vektoren(vektoren):
    vorlaeufig = VEKTOREN.with_suffix(".tmp")
    pd.to_pickle(vektoren, vorlaeufig)
    vorlaeufig.replace(VEKTOREN)


def verbinde():
    """Gemini-Client; der Schlüssel kommt aus der .env im Hauptordner, sonst aus der Umgebung.

    Die .env geht vor: VS Code lädt sie beim Start des Kernels in die Umgebung, dort bliebe ein später
    ausgetauschter Schlüssel sonst unbemerkt der alte.
    """
    from google import genai

    datei = HIER.parent.parent / ".env"
    if datei.exists():
        for zeile in datei.read_text(encoding="utf-8-sig").splitlines():
            if m := re.match(r"\s*(?:GEMINI_API_KEY|GOOGLE_API_KEY)\s*=\s*[\"']?([^\"'\s]+)", zeile):
                return genai.Client(api_key=m[1])
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        if os.environ.get(name):
            return genai.Client(api_key=os.environ[name])
    raise RuntimeError("Kein API-Schlüssel gefunden: GEMINI_API_KEY in der .env eintragen.")


def bette_ein(client, texte):
    """Ein Vektor je Text. Jeder Text ist ein eigener Content, sonst fasst das Modell alle zusammen."""
    from google.genai import errors, types

    inhalte = [types.Content(parts=[types.Part.from_text(text=t)]) for t in texte]
    for versuch in range(12):
        try:
            antwort = client.models.embed_content(
                model=MODELL, contents=inhalte,
                config=types.EmbedContentConfig(output_dimensionality=DIMENSIONEN))
            vektoren = [np.array(e.values, dtype=np.float16) for e in antwort.embeddings]
            if len(vektoren) != len(texte):
                raise RuntimeError(f"{len(texte)} Texte geschickt, {len(vektoren)} Vektoren erhalten")
            return vektoren
        except errors.APIError as fehler:
            if fehler.code == 402:
                raise RuntimeError("Google meldet fehlendes Guthaben für den verwendeten Schlüssel. Gehört er zu dem Projekt "
                                   "mit Guthaben (https://aistudio.google.com/api-keys)? Fertiges bleibt erhalten. "
                                   f"Antwort von Google: {fehler.message}") from None
            if fehler.code not in (408, 429, 500, 502, 503, 504) or versuch == 11 or "PerDay" in str(fehler):
                raise
            time.sleep(20)  # Kontingent pro Minute erschöpft oder Server überlastet
        except OSError:
            if versuch == 11:
                raise
            time.sleep(20)


def stand():
    """Zeigt, wie viele Absätze schon einen Vektor haben, und prüft deren Länge."""
    spalte = pd.concat([pd.read_pickle(t)["Text-Embeddings"] for t in TEILE], ignore_index=True)
    vorhanden = spalte.dropna()
    falsch = int((vorhanden.map(len) != DIMENSIONEN).sum())
    print(f"{len(vorhanden)} von {len(spalte)} Absätzen haben einen Vektor ({len(vorhanden) / len(spalte):.1%}), "
          f"es fehlen {len(spalte) - len(vorhanden)}, falsche Länge: {falsch}")


def vektorisiere(hoechstens=None):
    """Berechnet alle fehlenden Vektoren und schreibt sie in den Datensatz."""
    teile = [pd.read_pickle(t) for t in TEILE]
    vektoren = lade_vektoren()
    offen = {}
    for teil in teile:
        for titel, text, vektor in zip(teil["Titel"], teil["Text"], teil["Text-Embeddings"]):
            if vektor is None and (k := kennung(titel, text)) not in vektoren:
                offen[k] = eingabe(titel, text)
    offen = list(offen.items())[:hoechstens]
    print(f"{len(offen)} Texte zu vektorisieren, zusammen {sum(len(t) for _, t in offen) / 1e6:.1f} Mio. Zeichen")
    if offen:
        client, zaehler, beginn = verbinde(), Counter(), time.monotonic()
        bloecke = [offen[i:i + BLOCKGROESSE] for i in range(0, len(offen), BLOCKGROESSE)]
        with ThreadPoolExecutor(GLEICHZEITIG) as pool:
            auftraege = {pool.submit(bette_ein, client, [t for _, t in b]): b for b in bloecke}
            try:
                for nr, auftrag in enumerate(as_completed(auftraege), 1):
                    block = auftraege[auftrag]
                    vektoren.update(zip((k for k, _ in block), auftrag.result()))
                    zaehler["Vektoren"] += len(block)
                    if nr % 10 == 0:
                        speichere_vektoren(vektoren)
                    zeige_fortschritt(zaehler["Vektoren"], len(offen), beginn, zaehler, "")
            finally:
                pool.shutdown(wait=False, cancel_futures=True)
                speichere_vektoren(vektoren)
    fehlen = 0
    for datei, teil in zip(TEILE, teile):
        teil["Text-Embeddings"] = pd.Series(
            [v if v is not None else vektoren.get(kennung(titel, text))
             for titel, text, v in zip(teil["Titel"], teil["Text"], teil["Text-Embeddings"])],
            index=teil.index, dtype=object)
        fehlen += int(teil["Text-Embeddings"].isna().sum())
        teil.to_pickle(datei)
    print(f"Fertig. Absätze ohne Vektor: {fehlen}")
