"""
Datenzugriff und Suche auf dem BVerfGE-Datensatz aus Modul B3.

Dieses Modul weiß NICHTS von MCP oder LLMs. Es ist die "Fachlogik":
- Urteilsabsätze laden (die zehn Pickle-Dateien aus B3/data)
- lexikalische Suche (BM25) über alle Absätze
- Absätze/Randnummern einer Entscheidung lesen
- Zitationsnetz (wer zitiert wen?) auswerten
- Fundstellen wie "BVerfGE 7, 198 (205)" prüfen

Der MCP-Server (bverfge_mcp_server.py) ist nur eine dünne Schicht darüber.
Genau das ist die Idee von MCP: vorhandene Funktionen werden als standardisierte
"Tools" für beliebige KI-Agenten bereitgestellt.

Hinweis zur Suche: In B3 liegt der Fokus auf semantischer Suche mit Embeddings.
Die Spalte "Text-Embeddings" ist im Datensatz aber noch leer. Damit der Agent
ohne API-Kosten funktioniert, nutzen wir hier BM25 (klassische Stichwortsuche).
Ein Agent gleicht die Schwächen der Stichwortsuche teilweise aus, indem er
Suchanfragen umformuliert und mehrere Durchgänge macht.
"""

from __future__ import annotations

import glob
import os
import re
from collections import Counter
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import CountVectorizer

# Standardpfad: ../../B3 - .../data (relativ zu dieser Datei); per Umgebungsvariable änderbar
STANDARD_DATENORDNER = (
    Path(__file__).resolve().parents[2]
    / "B3 - Recherche und Belegbarkeit (RAG, Deep Research)"
    / "data"
)

ABSCHNITTE = [
    "Entscheidungsformel",
    "Tatbestand",
    "Zulässigkeit",
    "Begründetheit",
    "Entscheidungsgründe",
    "Sondervotum",
]

# "BVerfGE 7, 198", "BVerfGE 7, 198 (205)", "BVerfGE 7,198 (205 f.)", "BVerfGE 152, 152, Rn. 97"
FUNDSTELLE_RE = re.compile(
    r"BVerfGE\s*(?P<band>\d+)\s*,\s*(?P<seite>\d+)"
    r"(?:\s*[\(\[]\s*(?P<pinpoint>\d+)[^\)\]]*[\)\]])?"
    r"(?:[^\d]*?Rn\.?\s*(?P<rn>\d+))?",
    re.IGNORECASE,
)


# Abschnitte, die zu den Entscheidungsgründen zählen (also nicht Tatbestand/Tenor)
GRUENDE_RE = "Entscheidungsgründe|Zulässigkeit|Begründetheit|Sondervotum"

# Gliederungsziffern am Absatzanfang: "A.", "II.", "3.", "a)", "bb)", "(1)", "(a)"
GLIEDERUNG_RE = re.compile(r"^\s*((?:[A-H]|[IVX]{1,5}|\d{1,2})\.|[a-z]{1,2}\)|\([a-z]{1,2}\)|\(\d{1,2}\))\s+")


def _gliederungsebene(ziffer: str) -> int:
    """A. -> 0, I. -> 1, 1. -> 2, a) -> 3, aa) -> 4, (1) -> 5, (a) -> 6"""
    if re.fullmatch(r"[A-H]\.", ziffer):
        return 0
    if re.fullmatch(r"[IVX]+\.", ziffer):
        return 1
    if re.fullmatch(r"\d+\.", ziffer):
        return 2
    if re.fullmatch(r"[a-z]\)", ziffer):
        return 3
    if re.fullmatch(r"[a-z]{2}\)", ziffer):
        return 4
    if re.fullmatch(r"\(\d+\)", ziffer):
        return 5
    return 6


def normalisiere_fundstelle(text: str) -> str | None:
    """'bverfge 7,198 (205)' -> 'BVerfGE 7, 198'. None, wenn nicht erkennbar."""
    m = FUNDSTELLE_RE.search(text)
    if not m:
        return None
    return f"BVerfGE {int(m['band'])}, {int(m['seite'])}"


@dataclass
class Treffer:
    score: float
    fundstelle: str
    fundstelle_seite: str
    titel: str
    datum: str
    randnummer: str
    abschnitt: str
    text: str

    def als_dict(self, max_zeichen: int | None = 600) -> dict:
        text = self.text
        if max_zeichen and len(text) > max_zeichen:
            text = text[:max_zeichen].rsplit(" ", 1)[0] + " …"
        return {
            "score": round(self.score, 3),
            "fundstelle": self.fundstelle,
            "titel": self.titel,
            "datum": self.datum,
            "randnummer": self.randnummer,
            "zitierweise": zitierweise(self.fundstelle_seite, self.randnummer),
            "abschnitt": self.abschnitt,
            "text": text,
        }


def zitierweise(fundstelle_seite: str, randnummer: str) -> str:
    """Juristische Zitierweise, z.B. 'BVerfGE 7, 198 (205), Rn. 25'."""
    erste = fundstelle_seite.split(" | ")[0]
    if randnummer.isdigit():
        return f"{erste}, Rn. {randnummer}"
    return erste


class BVerfGEKorpus:
    """Hält alle Urteilsabsätze im Speicher und bietet Such-/Lesefunktionen."""

    def __init__(self, datenordner: str | Path | None = None, k1: float = 1.5, b: float = 0.75):
        ordner = Path(datenordner or os.environ.get("BVERFGE_DATA_DIR", STANDARD_DATENORDNER))
        dateien = sorted(glob.glob(str(ordner / "bverfge_cases_part_*.pkl")))
        if not dateien:
            raise FileNotFoundError(f"Keine bverfge_cases_part_*.pkl in {ordner} gefunden.")

        df = pd.concat([pd.read_pickle(f) for f in dateien], ignore_index=True)
        df["Abschnitt"] = df["Typ"].map(lambda t: ", ".join(t) if len(t) else "")
        df["Jahr"] = pd.to_numeric(df["Datum"].str[-4:], errors="coerce")
        # Randnummern als Zahl (Entscheidungsformel -> 0), damit wir Bereiche lesen können
        df["Rn_num"] = pd.to_numeric(df["Randnummer"], errors="coerce").fillna(0).astype(int)
        df["Seite_num"] = pd.to_numeric(
            df["Fundstelle_Seite"].str.extract(r"\((\d+)", expand=False), errors="coerce"
        )
        self.df = df
        self.k1, self.b = k1, b

    # ------------------------------------------------------------------ Index
    @cached_property
    def _bm25(self) -> tuple[CountVectorizer, sparse.csr_matrix]:
        """Baut einmalig die BM25-Gewichtsmatrix (Absätze x Wörter). Dauert ca. 5-10 s."""
        vec = CountVectorizer(lowercase=True, token_pattern=r"(?u)\b\w+\b", dtype=np.float32)
        tf = vec.fit_transform(self.df["Text"].values).tocsr()

        n_docs = tf.shape[0]
        doc_len = np.asarray(tf.sum(axis=1)).ravel()
        avgdl = doc_len.mean()
        df_t = np.bincount(tf.indices, minlength=tf.shape[1])
        idf = np.log(1 + (n_docs - df_t + 0.5) / (df_t + 0.5)).astype(np.float32)

        zeilen = np.repeat(np.arange(n_docs), np.diff(tf.indptr))
        f = tf.data
        norm = self.k1 * (1 - self.b + self.b * doc_len[zeilen] / avgdl)
        tf.data = (idf[tf.indices] * f * (self.k1 + 1) / (f + norm)).astype(np.float32)
        return vec, tf

    @cached_property
    def _eingehende_zitate(self) -> Counter:
        """Zählt für jede Entscheidung, aus welchen Entscheidungen sie zitiert wird."""
        zaehler: Counter = Counter()
        for quelle, zitate in zip(self.df["Citation"], self.df["Outgoing_Citations"]):
            for z in zitate:
                if z["Fundstelle"] != quelle:
                    zaehler[(z["Fundstelle"], quelle)] += 1
        return zaehler

    # ------------------------------------------------------------------ Suche
    def suche(
        self,
        anfrage: str,
        top_k: int = 8,
        abschnitt: str | None = None,
        ab_jahr: int | None = None,
        bis_jahr: int | None = None,
        nur_entscheidung: str | None = None,
        max_pro_entscheidung: int = 2,
    ) -> list[Treffer]:
        scores = self._scores(anfrage)

        maske = np.ones(len(scores), dtype=bool)
        if abschnitt:
            maske &= self.df["Abschnitt"].str.contains(abschnitt, case=False, regex=False).values
        if ab_jahr:
            maske &= (self.df["Jahr"] >= ab_jahr).values
        if bis_jahr:
            maske &= (self.df["Jahr"] <= bis_jahr).values
        if nur_entscheidung:
            fs = normalisiere_fundstelle(nur_entscheidung) or nur_entscheidung
            maske &= (self.df["Citation"] == fs).values
        scores = np.where(maske, scores, 0.0)

        # Die besten Kandidaten holen, dann pro Entscheidung begrenzen (mehr Vielfalt)
        kandidaten = np.argsort(-scores)[: top_k * 20]
        treffer, pro_fall = [], Counter()
        for i in kandidaten:
            if scores[i] <= 0 or len(treffer) >= top_k:
                break
            zeile = self.df.iloc[i]
            if pro_fall[zeile.Citation] >= max_pro_entscheidung:
                continue
            pro_fall[zeile.Citation] += 1
            treffer.append(self._treffer(i, float(scores[i])))
        return treffer

    def _scores(self, anfrage: str, zeilen: np.ndarray | None = None) -> np.ndarray:
        """BM25-Score jeder Zeile (oder nur der angegebenen Zeilen) für die Anfrage."""
        vec, W = self._bm25
        q = vec.transform([anfrage])
        q.data[:] = 1.0  # jedes Suchwort zählt einmal
        if zeilen is not None:
            W = W[zeilen]
        return np.asarray((W @ q.T).todense()).ravel()

    def _treffer(self, i: int, score: float = 0.0) -> Treffer:
        z = self.df.iloc[i]
        return Treffer(
            score=score,
            fundstelle=z.Citation,
            fundstelle_seite=z.Fundstelle_Seite,
            titel=z.Titel,
            datum=z.Datum,
            randnummer=z.Randnummer,
            abschnitt=z.Abschnitt,
            text=z.Text,
        )

    # ------------------------------------------------------------- Lesen
    def _entscheidung(self, fundstelle: str) -> pd.DataFrame:
        fs = normalisiere_fundstelle(fundstelle)
        if fs:
            teil = self.df[self.df["Citation"] == fs]
        else:  # Suche über den Titel, z.B. "Lüth" oder "Volkszählung"
            teil = self.df[self.df["Titel"].str.contains(fundstelle.strip(), case=False, regex=False)]
            if teil["Citation"].nunique() > 1:
                # exakter Titel gewinnt, sonst die erste Entscheidung
                exakt = teil[teil["Titel"].str.lower() == fundstelle.strip().lower()]
                teil = exakt if len(exakt) else teil[teil["Citation"] == teil["Citation"].iloc[0]]
        return teil

    def finde_titel(self, suchtext: str, limit: int = 15) -> list[dict]:
        teil = self.df[self.df["Titel"].str.contains(suchtext, case=False, regex=False)]
        uniq = teil.drop_duplicates("Citation").head(limit)
        return [{"fundstelle": r.Citation, "titel": r.Titel, "datum": r.Datum} for r in uniq.itertuples()]

    def entscheidung_info(self, fundstelle: str) -> dict | None:
        teil = self._entscheidung(fundstelle)
        if teil.empty:
            return None
        z = teil.iloc[0]
        formel = teil[teil["Randnummer"] == "Entscheidungsformel"]["Text"].tolist()
        gliederung = (
            teil[teil["Rn_num"] > 0]
            .groupby("Abschnitt", sort=False)["Rn_num"]
            .agg(["min", "max"])
            .reset_index()
        )
        zitiert = Counter(
            zt["Fundstelle"] for l in teil["Outgoing_Citations"] for zt in l if zt["Fundstelle"] != z.Citation
        )
        zitiert_von = self.zitierende_entscheidungen(z.Citation, limit=10)
        richter = next((r for r in teil["Richter"] if len(r)), [])
        return {
            "fundstelle": z.Citation,
            "titel": z.Titel,
            "datum": z.Datum,
            "aktenzeichen": z.Aktenzeichen,
            "url": z.Url,
            "richter": list(richter),
            "anzahl_randnummern": int(teil["Rn_num"].max()),
            "entscheidungsformel": formel,
            "gliederung": [
                {"abschnitt": r.Abschnitt or "(ohne)", "rn_von": int(r.min), "rn_bis": int(r.max)}
                for r in gliederung.itertuples()
            ],
            "meistzitierte_entscheidungen": [{"fundstelle": f, "anzahl": n} for f, n in zitiert.most_common(10)],
            "zitiert_von": zitiert_von,
        }

    def lies_randnummern(self, fundstelle: str, von_rn: int, bis_rn: int | None = None) -> list[Treffer]:
        teil = self._entscheidung(fundstelle)
        bis_rn = bis_rn if bis_rn is not None else von_rn
        auswahl = teil[(teil["Rn_num"] >= von_rn) & (teil["Rn_num"] <= bis_rn)]
        return [self._treffer(i) for i in auswahl.index]

    # -------------------------------------------------------- Zitationsnetz
    def zitierte_entscheidungen(self, fundstelle: str, rn: int | None = None) -> list[dict]:
        teil = self._entscheidung(fundstelle)
        if rn is not None:
            teil = teil[teil["Rn_num"] == rn]
        zaehler: Counter = Counter()
        stellen: dict[str, list[str]] = {}
        for quelle, rn_q, zitate in zip(teil["Citation"], teil["Randnummer"], teil["Outgoing_Citations"]):
            for zt in zitate:
                if zt["Fundstelle"] == quelle:
                    continue
                zaehler[zt["Fundstelle"]] += 1
                stellen.setdefault(zt["Fundstelle"], []).append(f"Rn. {rn_q}")
        titel = self.df.drop_duplicates("Citation").set_index("Citation")["Titel"]
        return [
            {
                "fundstelle": f,
                "titel": titel.get(f, "(nicht im Datensatz)"),
                "anzahl": n,
                "zitiert_in": sorted(set(stellen[f]), key=lambda s: int(re.sub(r"\D", "", s) or 0))[:10],
            }
            for f, n in zaehler.most_common(25)
        ]

    def zitierende_entscheidungen(self, fundstelle: str, limit: int = 25) -> list[dict]:
        fs = normalisiere_fundstelle(fundstelle) or fundstelle
        if not fs.startswith("BVerfGE"):
            teil = self._entscheidung(fundstelle)
            if teil.empty:
                return []
            fs = teil["Citation"].iloc[0]
        meta = self.df.drop_duplicates("Citation").set_index("Citation")[["Titel", "Datum"]]
        ergebnis = [
            {"fundstelle": quelle, "titel": meta.at[quelle, "Titel"], "datum": meta.at[quelle, "Datum"], "anzahl": n}
            for (ziel, quelle), n in self._eingehende_zitate.items()
            if ziel == fs
        ]
        ergebnis.sort(key=lambda d: -d["anzahl"])
        return ergebnis[:limit]

    # ------------------------------------------- Rechtsfragen an Entscheidungsgründe
    def gliederung_entscheidungsgruende(self, fundstelle: str) -> dict | None:
        """Inhaltsverzeichnis der Entscheidungsgründe aus den Gliederungsziffern
        (A. / I. / 1. / a) / aa) / (1)) – so, wie Jurist:innen eine Entscheidung überfliegen."""
        teil = self._entscheidung(fundstelle)
        if teil.empty:
            return None
        gruende = teil[teil["Abschnitt"].str.contains(GRUENDE_RE) & ~teil["Abschnitt"].str.contains("Sondervotum")]
        punkte = []
        for r in gruende.itertuples():
            m = GLIEDERUNG_RE.match(r.Text)
            if not m:
                continue
            rest = r.Text[m.end():]
            satzende = rest.find(". ", 20)
            obersatz = rest[: satzende + 1] if 0 < satzende < 220 else rest[:220].rsplit(" ", 1)[0] + " …"
            punkte.append({"rn": int(r.Rn_num), "ebene": _gliederungsebene(m.group(1)), "ziffer": m.group(1), "obersatz": obersatz})
        return {
            "fundstelle": teil["Citation"].iloc[0],
            "titel": teil["Titel"].iloc[0],
            "rn_bereich_gruende": [int(gruende["Rn_num"].min()), int(gruende["Rn_num"].max())] if len(gruende) else None,
            "gliederung": punkte,
        }

    def rechtsfrage_in_entscheidung(
        self, fundstelle: str, rechtsfrage: str, top_k: int = 4, kontext: int = 1, mit_sondervotum: bool = False
    ) -> dict | None:
        """Sucht NUR in den Entscheidungsgründen EINER Entscheidung nach den Passagen, die eine
        konkrete Rechtsfrage beantworten, und liefert sie mit Nachbar-Randnummern als Kontext."""
        teil = self._entscheidung(fundstelle)
        if teil.empty:
            return None
        gruende = teil[teil["Abschnitt"].str.contains(GRUENDE_RE)]
        if not mit_sondervotum:
            gruende = gruende[~gruende["Abschnitt"].str.contains("Sondervotum")]
        if gruende.empty:
            return {"fundstelle": teil["Citation"].iloc[0], "passagen": [], "hinweis": "Keine Entscheidungsgründe im Datensatz."}

        scores = self._scores(rechtsfrage, gruende.index.to_numpy())
        beste = [i for i in np.argsort(-scores)[:top_k] if scores[i] > 0]
        treffer_rn = {int(gruende["Rn_num"].iloc[i]): float(scores[i]) for i in beste}

        # Treffer um +/- kontext Randnummern erweitern und zu zusammenhängenden Blöcken verschmelzen
        gewuenscht = sorted({rn + d for rn in treffer_rn for d in range(-kontext, kontext + 1)})
        bloecke: list[list[int]] = []
        for rn in gewuenscht:
            if bloecke and rn == bloecke[-1][-1] + 1:
                bloecke[-1].append(rn)
            else:
                bloecke.append([rn])

        passagen = []
        for block in bloecke:
            absaetze = teil[teil["Rn_num"].isin(block) & (teil["Rn_num"] > 0)]
            if absaetze.empty:
                continue
            treffer_im_block = [rn for rn in block if rn in treffer_rn]
            passagen.append({
                "rn_von": int(absaetze["Rn_num"].min()),
                "rn_bis": int(absaetze["Rn_num"].max()),
                "treffer_rn": treffer_im_block,
                "relevanz": round(max(treffer_rn[rn] for rn in treffer_im_block), 3),
                "zitierweise": zitierweise(absaetze["Fundstelle_Seite"].iloc[0], str(treffer_im_block[0])),
                "abschnitt": absaetze["Abschnitt"].iloc[0],
                "text": "\n".join(f"[Rn. {r.Randnummer}] {r.Text}" for r in absaetze.itertuples()),
            })
        passagen.sort(key=lambda p: -p["relevanz"])
        return {
            "fundstelle": teil["Citation"].iloc[0],
            "titel": teil["Titel"].iloc[0],
            "datum": teil["Datum"].iloc[0],
            "rechtsfrage": rechtsfrage,
            "passagen": passagen,
        }

    def rechtsfrage_vergleichen(self, rechtsfrage: str, fundstellen: list[str], top_k: int = 2) -> list[dict]:
        """Dieselbe Rechtsfrage an mehrere Entscheidungen stellen – chronologisch sortiert,
        um eine Rechtsprechungslinie (Entwicklung, Bestätigung, Abweichung) sichtbar zu machen."""
        ergebnisse = []
        for fs in fundstellen:
            res = self.rechtsfrage_in_entscheidung(fs, rechtsfrage, top_k=top_k, kontext=0)
            if res is None:
                ergebnisse.append({"fundstelle": fs, "fehler": "nicht gefunden"})
            else:
                ergebnisse.append(res)
        def datum_key(e: dict):
            d = e.get("datum", "01.01.9999").split(".")
            return (d[2], d[1], d[0])
        return sorted(ergebnisse, key=datum_key)

    # ---------------------------------------------------------- Belegprüfung
    def pruefe_fundstelle(self, zitat: str) -> dict:
        """Prüft, ob eine Fundstelle existiert, und liefert den Originaltext an der Stelle.

        Das ist der Kern der "Belegbarkeit": Ein LLM kann Fundstellen erfinden.
        Dieses Tool prüft deterministisch gegen den Datensatz.
        """
        m = FUNDSTELLE_RE.search(zitat)
        if not m:
            return {"gueltig": False, "grund": "Keine Fundstelle im Format 'BVerfGE <Band>, <Seite>' erkannt."}
        fs = f"BVerfGE {int(m['band'])}, {int(m['seite'])}"
        teil = self.df[self.df["Citation"] == fs]
        if teil.empty:
            return {"gueltig": False, "fundstelle": fs, "grund": "Entscheidung nicht im Datensatz (oder falsche Fundstelle)."}

        info = {"fundstelle": fs, "titel": teil["Titel"].iloc[0], "datum": teil["Datum"].iloc[0]}
        if m["rn"]:
            rn = int(m["rn"])
            absatz = teil[teil["Rn_num"] == rn]
            if absatz.empty:
                return {**info, "gueltig": False, "grund": f"Rn. {rn} existiert nicht (max. Rn. {teil['Rn_num'].max()})."}
            return {**info, "gueltig": True, "stelle": f"Rn. {rn}", "absaetze": [self._treffer(i).als_dict(None) for i in absatz.index]}
        if m["pinpoint"]:
            seite = int(m["pinpoint"])
            absatz = teil[teil["Seite_num"] == seite]
            min_s, max_s = teil["Seite_num"].min(), teil["Seite_num"].max()
            if absatz.empty and min_s <= seite <= max_s + 1:
                # Kein Absatz beginnt auf dieser Seite -> der vorherige Absatz läuft über sie hinweg
                absatz = teil[teil["Seite_num"] < seite].tail(1)
            if absatz.empty:
                return {**info, "gueltig": False, "grund": f"Seite {seite} liegt außerhalb der Entscheidung (S. {min_s:.0f}-{max_s:.0f})."}
            return {**info, "gueltig": True, "stelle": f"S. {seite}", "absaetze": [self._treffer(i).als_dict(None) for i in absatz.index]}
        return {**info, "gueltig": True, "stelle": "gesamte Entscheidung"}

    def alle_entscheidungen(self) -> list[dict]:
        uniq = self.df.drop_duplicates("Citation")
        return [{"fundstelle": r.Citation, "titel": r.Titel, "datum": r.Datum} for r in uniq.itertuples()]
