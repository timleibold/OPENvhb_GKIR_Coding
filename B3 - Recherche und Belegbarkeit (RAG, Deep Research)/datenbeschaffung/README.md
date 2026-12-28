# Datenbeschaffung: BVerfGE-Datensatz aus der amtlichen Sammlung

Das Notebook `BVerfGE_Datensatz.ipynb` öffnen, Kernel `.venv` wählen und die Zellen der Reihe nach ausführen. Es sammelt alle verlinkten Entscheidungen aus der [amtlichen Sammlung](https://www.bundesverfassungsgericht.de/DE/Entscheidungen/EntscheidungenAusDerAmtlichenSammlung/entscheidungenAusDerAmtlichenSammlung_node.html) des Bundesverfassungsgerichts, lädt sie nacheinander herunter und bereitet sie absatzweise mit Randnummer auf.

| Datei | Inhalt |
|---|---|
| `BVerfGE_Datensatz.ipynb` | Ablauf in Zellen, mit Testzelle |
| `abruf.py` | Links sammeln, Entscheidungen herunterladen |
| `aufbereitung.py` | HTML lesen, Metadaten zuweisen, Tabellen speichern |
| `korrekturen.py`, `abbildungen.json`, `umlaute.json` | geprüfte Korrekturen einzelner Entscheidungen, Abschriften der Tabellen und Formeln, die die Website nur als Bild zeigt |
| `vektorisierung.py` | fehlende Vektoren mit Gemini berechnen |
| `daten/links.csv` | alle Einträge der amtlichen Sammlung mit Fundstelle, Datum, Aktenzeichen, Bezeichnung und Link |
| `daten/html/` | heruntergeladene Seiten, unverändert |
| `daten/vektoren.pkl` | neu berechnete Vektoren, damit nichts doppelt berechnet wird |
| `daten/datensatz/` | Ergebnis im Format des alten Datensatzes und `bericht.csv` |
| `bverfg_scraper.py`, `html/`, `data_neu/` | erster Ansatz, ausgehend vom alten Datensatz; durch das Notebook ersetzt |

`daten/`, `html/` und `data_neu/` stehen in `.gitignore`.

## Umfang und Dauer

Verlinkt sind 1.016 verschiedene Entscheidungen, fast alle ab 1990; für die meisten älteren gibt es keinen Link. Der Gesamtlauf dauert gut eine Stunde; zwischen zwei Abrufen liegen zufällig 2 bis 5 Sekunden (`PAUSE` in `abruf.py`). Die [robots.txt](https://www.bundesverfassungsgericht.de/robots.txt) des Gerichts nennt 30 Sekunden. Lehnt der Server häufig Verbindungen ab, den Wert erhöhen. Der Lauf lässt sich jederzeit unterbrechen und fortsetzen.

Der Server setzt Verbindungen phasenweise zurück. Das Skript wartet dann 1, 2, 5, 15 und 30 Minuten, bevor es anhält.

BVerfGE 34, 269 (Soraya) gibt es auf der Website nur auf Englisch, der deutsche Text kommt aus dem alten Datensatz. Falsche Links des Registers sind in `abruf.py` berichtigt (`RICHTIGE_LINKS`). Bei Eilentscheidungen mit „gesondert übermittelter“ Begründung lädt das Skript die Begründung von ihrer eigenen Seite nach.

## Woher die Angaben kommen

- **Text, Randnummer, Datum, Aktenzeichen:** vom Gericht. Weichen Register und Entscheidungsseite beim Datum ab, zählt die Mehrheit der Angaben. Rubrum, Leitsätze und Inhaltsverzeichnis sind nicht enthalten. Ein Absatz kann mehrere Randnummern tragen (`293-294`). Tabellen und Formeln, die die Website nur als Bild zeigt (15 Bilder in 5 Entscheidungen), sind abgeschrieben und, soweit möglich, rechnerisch geprüft. Zeigt die Website keine Randnummern, zählt das Skript die Absätze; fehlt nur eine einzelne Zahl, ergänzt es sie. Beides steht im Bericht.
- **Richter:** aus den Unterschriften, bei Sondervoten aus deren Überschrift.
- **Titel, Seite je Absatz, Typ:** aus dem alten Datensatz (`../Archiv/data`), soweit die Entscheidung dort enthalten ist. Sonst ist der Titel die amtliche Bezeichnung, die Seite die Anfangsseite, und der Typ ergibt sich aus der Gliederung (erster Hauptteil Tatbestand, danach Entscheidungsgründe). In der Stichprobe stimmte dieser Typ zu 98 % mit dem alten Datensatz überein.
- **Text-Embeddings:** nur bei gleichem Wortlaut aus dem alten Datensatz übernommen, sonst zunächst `None`. `vektorisiere()` berechnet sie mit demselben Modell (`gemini-embedding-2`, 768 Dimensionen) und derselben Textform (`title: ... | text: ...`). Erst danach den Inhalt von `daten/datensatz/` (nur die pkl-Dateien) nach `../data` kopieren; von dort lesen A4.3, B3.10 und B5.8.

## Berichtigungen

Der Bericht trennt `Hinweise` (offen, derzeit keine) und `Anmerkungen` (geklärt oder berichtigt). Diese Stellen fehlen auf der Website und stammen deshalb **aus dem alten Datensatz**:

- E 34, 269: ganzer Text
- E 97, 228 Rn. 32; E 98, 70 Rn. 6; E 99, 1 Rn. 77
- E 100, 226: Entscheidungsformel; E 105, 365 und E 121, 317: Teile davon
- E 6, 32: zwei Entwurfsfassungen in Rn. 21; E 10, 59: drei Absätze, angehängt an Rn. 15

In E 100, 209 und E 103, 225 fehlen auf der Website alle Umlaute, „ß“ und „§“; das Skript stellt die Schreibweise wieder her (`umlaute.json`, für E 103, 225 zusätzlich der alte Datensatz).

`bereite_auf(mit_altdaten=False)` lässt die ergänzten Texte weg und verwendet ausschließlich Angaben des Gerichts.

## Alter Datensatz

Der alte Datensatz liegt in `../Archiv/data`. `Archiv/` steht in `.gitignore` und existiert deshalb nur lokal. Ohne ihn arbeitet `bereite_auf()` wie mit `mit_altdaten=False`.

## Wenn sich die Website ändert

`lies_entscheidung()` in `aufbereitung.py` kennt zwei Seitenaufbauten (Spalte `Aufbau` im Bericht). Erscheint „nicht lesbar“ oder weicht die Zahl der Randnummern von der Angabe auf der Website ab, dort anpassen und `bereite_auf()` wiederholen. Neu laden ist nicht nötig.
