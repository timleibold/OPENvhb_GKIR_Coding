# Generative KI im Recht: Begleitcode zu den Coding-Einheiten

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?urlpath=lab)

Dieses Repository enthält den Programmcode zum OPEN vhb-Kurs „Generative KI im Recht“. Hier liegen alle Einheiten, in denen Sie selbst Code ausführen: die Python-Grundlagen, die semantische Suche mit Entscheidungen des Bundesverfassungsgerichts, ein einfacher Rechercheagent und die Projekte zum agentischen Programmieren.

Der Code steht in **Jupyter-Notebooks** (Dateiendung `.ipynb`). Ein Notebook besteht aus Textabschnitten und Code-Zellen. Jede Code-Zelle führen Sie einzeln aus und sehen das Ergebnis direkt darunter. Sie können den Code verändern und erneut ausführen; geht dabei etwas schief, holen Sie sich die ursprüngliche Fassung einfach wieder.

Programmierkenntnisse setzt der Kurs nicht voraus. Die Einheit A4 beginnt bei null.

---

## Inhaltsverzeichnis

1. [Was liegt wo?](#1-was-liegt-wo)
2. [Zwei Wege zum Arbeiten: VS Code oder Binder](#2-zwei-wege-zum-arbeiten-vs-code-oder-binder)
3. [Weg A: Lokal mit VS Code (empfohlen)](#3-weg-a-lokal-mit-vs-code-empfohlen)
4. [Weg B: Im Browser mit Binder](#4-weg-b-im-browser-mit-binder)
5. [API-Schlüssel für OpenAI und Gemini](#5-api-schlüssel-für-openai-und-gemini)
6. [Der BVerfGE-Datensatz](#6-der-bverfge-datensatz)
7. [Häufige Probleme](#7-häufige-probleme)
8. [Hinweise zur Nutzung](#8-hinweise-zur-nutzung)

---

## 1. Was liegt wo?

```
OpenVHB_LegalAI_Coding/
├── A4 - Vertiefung (Python-Grundlagen)/
│   ├── Code/                  Notebooks 00 bis 11, aufeinander aufbauend
│   └── Code 1/                Tokenisierung von Text
├── B3 - Recherche und Belegbarkeit (RAG, Deep Research)/
│   ├── Code/                  Vektorisierung und semantische Suche
│   ├── data/                  BVerfGE-Datensatz (10 Dateien)
│   └── bverfg_rag.ipynb       Aufbereitung des Datensatzes
├── B5 - Agentische Systeme/
│   └── Rechercheagent.ipynb   Ein einfacher Rechercheagent
├── B7 - Vertiefung (Agentisches Programmieren,Vibe Coding)/
│   └── Projekt1.ipynb, Projekt2.ipynb
├── binder/                    Einrichtung für Binder (nicht verändern)
├── .env.example               Vorlage für Ihre API-Schlüssel
├── pyproject.toml, uv.lock    Paketliste für die lokale Einrichtung
└── README.md                  diese Anleitung
```

Die Spalte „Voraussetzung“ zeigt, was ein Notebook außer Python braucht. Notebooks ohne Eintrag laufen sofort und ohne Internetverbindung. Über „Binder“ öffnen Sie das Notebook direkt im Browser (siehe [Abschnitt 4](#4-weg-b-im-browser-mit-binder)).

### A4: Python-Grundlagen

| Notebook | Thema | Voraussetzung | |
|---|---|---|---|
| `Code/00_Datentypen.ipynb` | Datentypen | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F00_Datentypen.ipynb) |
| `Code/01_Methoden.ipynb` | Methoden | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F01_Methoden.ipynb) |
| `Code/02_Operatoren.ipynb` | Operatoren | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F02_Operatoren.ipynb) |
| `Code/03_Variablen.ipynb` | Variablen | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F03_Variablen.ipynb) |
| `Code/04_if_else_elif.ipynb` | Bedingungen | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F04_if_else_elif.ipynb) |
| `Code/05_Schleifen.ipynb` | Schleifen | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F05_Schleifen.ipynb) |
| `Code/06_Listen.ipynb` | Listen | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F06_Listen.ipynb) |
| `Code/07_Funktionen.ipynb` | Funktionen | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F07_Funktionen.ipynb) |
| `Code/08_Python_Libraries.ipynb` | Bibliotheken, Web-Scraping, Tabellen | Internet | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F08_Python_Libraries.ipynb) |
| `Code/09_OOP.ipynb` | Objektorientierte Programmierung | | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F09_OOP.ipynb) |
| `Code/10_Informationsextraktion _mit_RegEx.ipynb` | BVerfGE-Zitate mit regulären Ausdrücken finden | Datensatz | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F10_Informationsextraktion%20_mit_RegEx.ipynb) |
| `Code/11_KI_und_Python.ipynb` | Sprachmodelle aus Python ansprechen | OpenAI- und Gemini-Schlüssel | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%2F11_KI_und_Python.ipynb) |
| `Code 1/tokens.ipynb` | Tokenisierung von Text | Internet | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FCode%201%2Ftokens.ipynb) |

### B3: Recherche und Belegbarkeit (RAG)

| Notebook | Thema | Voraussetzung | |
|---|---|---|---|
| `Code/vektorsierung_von_text.ipynb` | Text in Vektoren umwandeln | Gemini-Schlüssel | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=B3%20-%20Recherche%20und%20Belegbarkeit%20%28RAG%2C%20Deep%20Research%29%2FCode%2Fvektorsierung_von_text.ipynb) |
| `B3.9_Vektorsemantischer_Aehnlichkietsvergleich.ipynb` | Kosinus-Ähnlichkeit und semantische Suche mit Gemini-Embeddings | Gemini-Schlüssel (kostenlos, siehe [Abschnitt 5](#gemini-api-schlüssel-in-google-ai-studio-erstellen-kostenloser-einstieg)) | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=B3%20-%20Recherche%20und%20Belegbarkeit%20%28RAG%2C%20Deep%20Research%29%2FB3.9_Vektorsemantischer_Aehnlichkietsvergleich.ipynb) |
| `Code/semantische_suche.ipynb` | Semantische Suche mit Embeddings | Gemini- und OpenAI-Schlüssel | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=B3%20-%20Recherche%20und%20Belegbarkeit%20%28RAG%2C%20Deep%20Research%29%2FCode%2Fsemantische_suche.ipynb) |
| `bverfg_rag.ipynb` | Aufbereitung des BVerfGE-Datensatzes | Datensatz | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=B3%20-%20Recherche%20und%20Belegbarkeit%20%28RAG%2C%20Deep%20Research%29%2Fbverfg_rag.ipynb) |

### B5: Agentische Systeme

| Notebook | Thema | Voraussetzung | |
|---|---|---|---|
| `Rechercheagent.ipynb` | Ein Agent recherchiert im BVerfGE-Datensatz | OpenAI-Schlüssel, Datensatz | [Binder](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?labpath=B5%20-%20Agentische%20Systeme%2FRechercheagent.ipynb) |

### B7: Agentisches Programmieren und Vibe Coding

Die Projekt-Notebooks `Projekt1.ipynb` und `Projekt2.ipynb` sind in Vorbereitung und werden ergänzt. Für diese Einheit ist der lokale Weg über VS Code vorgesehen, weil Sie dort mit einem Coding-Agenten direkt in Ihren Dateien arbeiten.

---

## 2. Zwei Wege zum Arbeiten: VS Code oder Binder

| | **Weg A: VS Code (empfohlen)** | **Weg B: Binder** |
|---|---|---|
| Einrichtung | einmalig, ca. 15 bis 30 Minuten | keine, ein Klick genügt |
| Wo läuft der Code? | auf Ihrem Rechner | auf einem öffentlichen Server, bedient im Browser |
| Ihre Änderungen | bleiben gespeichert | gehen mit dem Ende der Sitzung verloren, wenn Sie sie nicht herunterladen |
| API-Schlüssel | einmal in einer Datei hinterlegt | in jeder Sitzung neu eingeben |
| Coding-Agenten (B7) | ja | nein |
| Geeignet für | die gesamte Kursarbeit | schnelles Ausprobieren, Rechner ohne Installationsrechte |

Wir empfehlen Weg A. Wer sich die Einrichtung zunächst sparen möchte, beginnt mit Binder und wechselt später.

---

## 3. Weg A: Lokal mit VS Code (empfohlen)

Sie richten drei Programme ein: **VS Code** als Arbeitsumgebung, **Git** zum Herunterladen und Aktualisieren des Repositorys und **uv**, das Python und alle benötigten Pakete installiert. Eine bereits vorhandene Python-Installation brauchen Sie nicht; uv lädt die passende Version selbst.

### Schritt 1: Programme installieren

**VS Code** laden Sie unter <https://code.visualstudio.com> herunter und installieren es wie jedes andere Programm.

Öffnen Sie danach in VS Code links die Erweiterungen (Symbol mit vier Quadraten oder `Strg + Umschalt + X`, auf dem Mac `Cmd + Umschalt + X`) und installieren Sie die beiden Erweiterungen von Microsoft:

- **Python**
- **Jupyter**

**Git** ist auf dem Mac meist schon vorhanden. Prüfen Sie es im Terminal mit `git --version`; fehlt Git, bietet macOS die Installation an. Unter Windows laden Sie Git unter <https://git-scm.com/downloads> und übernehmen bei der Installation die Voreinstellungen.

**uv** installieren Sie über das Terminal. In VS Code öffnen Sie es über das Menü *Terminal → Neues Terminal*.

macOS und Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Schließen Sie das Terminal danach und öffnen Sie ein neues, damit der Befehl `uv` bekannt ist. Mit `uv --version` prüfen Sie, ob die Installation geklappt hat.

### Schritt 2: Repository klonen

„Klonen“ bedeutet, eine vollständige Kopie des Repositorys auf Ihren Rechner zu holen. Wechseln Sie im Terminal in den Ordner, in dem der Kursordner liegen soll (zum Beispiel mit `cd Documents`), und führen Sie aus:

```bash
git clone https://github.com/timleibold/OpenVHB_LegalAI_Coding.git
```

Öffnen Sie dann den neuen Ordner in VS Code: *Datei → Ordner öffnen…* und `OpenVHB_LegalAI_Coding` auswählen. Fragt VS Code, ob Sie den Autoren des Ordners vertrauen, bestätigen Sie mit „Ja“. Andernfalls lädt VS Code später Ihre API-Schlüssel nicht.

> **Ohne Terminal:** In VS Code öffnen Sie die Befehlspalette (`Strg + Umschalt + P`, Mac: `Cmd + Umschalt + P`), geben „Git: Clone“ ein und fügen die Adresse oben ein. Als Notlösung ohne Git laden Sie auf GitHub über *Code → Download ZIP* ein ZIP-Archiv herunter. Spätere Aktualisierungen können Sie dann aber nicht mit einem Befehl übernehmen.

### Schritt 3: Python-Umgebung einrichten

Im Terminal von VS Code, das jetzt im Kursordner steht:

```bash
uv sync
```

uv lädt die passende Python-Version, legt im Kursordner einen Unterordner `.venv` an und installiert dort alle Pakete. `.venv` ist eine „virtuelle Umgebung“, also eine abgeschlossene Python-Installation nur für diesen Kurs; Ihre übrige Rechnerkonfiguration bleibt unberührt. Beim ersten Mal dauert das einige Minuten.

### Schritt 4: API-Schlüssel hinterlegen

Dieser Schritt ist nur für die Notebooks nötig, die in den Tabellen oben einen Schlüssel verlangen. Wie Sie einen Schlüssel bekommen, steht in [Abschnitt 5](#5-api-schlüssel-für-openai-und-gemini).

1. Kopieren Sie die Datei `.env.example` und nennen Sie die Kopie `.env` (mit Punkt am Anfang, ohne Endung).
2. Tragen Sie Ihre Schlüssel hinter dem Gleichheitszeichen ein, ohne Anführungszeichen und Leerzeichen:

   ```
   OPENAI_API_KEY=sk-...
   GEMINI_API_KEY=...
   ```

3. Speichern Sie die Datei.

VS Code liest die Datei `.env` beim Start eines Notebooks ein. Git ignoriert sie, Ihre Schlüssel landen also nicht versehentlich auf GitHub.

> Unter macOS blendet der Finder Dateien mit einem Punkt am Anfang aus. Legen Sie die Datei deshalb am einfachsten direkt in VS Code an: Rechtsklick auf `.env.example` → *Kopieren*, Rechtsklick in den Ordner → *Einfügen*, dann die Kopie umbenennen.

### Schritt 5: Notebook öffnen und den Kernel wählen

Öffnen Sie links im Explorer ein Notebook, etwa `A4 - Vertiefung (Python-Grundlagen)/Code/00_Datentypen.ipynb`.

Oben rechts steht **„Kernel auswählen“** (englisch *Select Kernel*). Der Kernel ist das Python-Programm, das Ihre Zellen ausführt. Klicken Sie darauf, wählen Sie *Python-Umgebungen* und dann den Eintrag mit **`.venv`**. VS Code merkt sich die Wahl für jedes Notebook.

Jetzt führen Sie eine Zelle mit dem Dreieck links neben der Zelle oder mit `Umschalt + Enter` aus.

### Aktualisierungen übernehmen

Wir ergänzen und korrigieren das Repository während des Kurses. Neue Inhalte holen Sie im Terminal mit:

```bash
git pull
```

Haben Sie ein Notebook verändert, das wir ebenfalls geändert haben, meldet Git einen Konflikt. Das vermeiden Sie, indem Sie für eigene Experimente eine Kopie anlegen (Rechtsklick auf das Notebook → *Kopieren* → *Einfügen*, zum Beispiel als `00_Datentypen_meine_Version.ipynb`). Kommt es trotzdem zum Konflikt, verwerfen Sie Ihre Änderungen an der Originaldatei und führen `git pull` erneut aus:

```bash
git checkout -- "<Pfad zur Datei>"
```

Ändert sich die Paketliste, holen Sie die neuen Pakete nach dem `git pull` mit einem weiteren `uv sync`.

### Alternative ohne uv

Wer bereits mit Python 3.12 oder neuer und `pip` arbeitet, kann die Umgebung auch so anlegen:

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate
```

Unter Windows lautet der zweite Befehl `.venv\Scripts\activate`. Danach:

```bash
pip install -r binder/requirements.txt
```

---

## 4. Weg B: Im Browser mit Binder

[Binder](https://mybinder.org) startet das Repository auf einem öffentlichen Server und öffnet es in **JupyterLab** im Browser. Sie installieren nichts und brauchen kein Konto.

### Starten

- **Ganzes Repository:** [![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/timleibold/OpenVHB_LegalAI_Coding.git/HEAD?urlpath=lab)
- **Einzelnes Notebook:** über den Link „Binder“ in den Tabellen in [Abschnitt 1](#1-was-liegt-wo).

Der Start dauert meist ein bis zwei Minuten. Wurde das Repository kurz zuvor geändert, baut Binder die Umgebung neu auf; das kann zehn Minuten oder länger dauern. Lassen Sie den Tab dann geöffnet.

In JupyterLab sehen Sie links den Dateibaum. Ein Doppelklick öffnet ein Notebook, `Umschalt + Enter` führt eine Zelle aus.

### Was Sie bei Binder wissen müssen

- **Nichts wird dauerhaft gespeichert.** Die Sitzung endet, wenn Sie den Tab schließen oder einige Minuten nichts tun, und spätestens nach einigen Stunden. Danach sind alle Änderungen verloren. Wollen Sie Ihre Arbeit behalten, laden Sie das Notebook vorher herunter: Rechtsklick auf die Datei im Dateibaum → *Download*.
- **Eigene Notebooks wieder hochladen:** Über den Pfeil nach oben über dem Dateibaum laden Sie eine gespeicherte Datei in eine neue Sitzung.
- **Begrenzte Rechenleistung.** Binder ist ein kostenloses Angebot mit wenig Arbeitsspeicher. Bei hoher Auslastung kann der Start fehlschlagen; versuchen Sie es dann einige Minuten später erneut.
- **Keine Coding-Agenten.** Für B7 benötigen Sie Weg A.

### API-Schlüssel in Binder eingeben

Eine `.env`-Datei sollten Sie in Binder nicht anlegen, denn der Server gehört nicht Ihnen. Geben Sie den Schlüssel stattdessen zu Beginn jeder Sitzung verdeckt ein. Fügen Sie dazu ganz oben im Notebook eine neue Code-Zelle ein und führen Sie sie als erste aus:

```python
import os
from getpass import getpass

os.environ["OPENAI_API_KEY"] = getpass("OpenAI-API-Schlüssel: ")
os.environ["GEMINI_API_KEY"] = getpass("Gemini-API-Schlüssel: ")
```

Brauchen Sie nur einen der beiden Schlüssel, lassen Sie die andere Zeile weg. Die Eingabe wird weder angezeigt noch im Notebook gespeichert. **Schreiben Sie den Schlüssel nie als Text in eine Zelle**, schon gar nicht in ein Notebook, das Sie herunterladen und weitergeben. Das Notebook `Rechercheagent.ipynb` fragt den Schlüssel bereits selbst ab.

---

## 5. API-Schlüssel für OpenAI und Gemini

Einige Notebooks schicken Anfragen an die Sprachmodelle von OpenAI oder Google (Gemini). Dafür brauchen Sie einen eigenen **API-Schlüssel**: eine lange Zeichenfolge, mit der sich Ihr Programm beim Anbieter ausweist. Der Schlüssel ist an Ihr Konto gebunden. Wer ihn kennt, kann auf Ihre Kosten Anfragen stellen.

| Anbieter | Schlüssel erstellen | Name in `.env` |
|---|---|---|
| OpenAI | <https://platform.openai.com/api-keys> | `OPENAI_API_KEY` |
| Google Gemini | <https://aistudio.google.com/apikey> | `GEMINI_API_KEY` |

### Gemini-API-Schlüssel in Google AI Studio erstellen (kostenloser Einstieg)

Für den Einstieg empfehlen wir Google: Die Gemini API hat ein kostenloses Kontingent, das für die Kursnotebooks (etwa B3.9) in der Regel ausreicht. Sie brauchen dafür nur ein Google-Konto, keine Zahlungsart.

1. Öffnen Sie <https://aistudio.google.com/apikey> und melden Sie sich mit Ihrem Google-Konto an. Beim ersten Aufruf bestätigen Sie die Nutzungsbedingungen.
2. Neue Konten erhalten automatisch ein Standardprojekt und oft schon einen ersten Schlüssel. Sonst klicken Sie auf **„Create API key“** und wählen im Dialog ein Projekt aus oder legen eines an. Jeder Schlüssel gehört zu einem Google-Cloud-Projekt.
   *Sie nutzen Google Cloud bereits?* Dann legt AI Studio kein Projekt automatisch an. Importieren Sie ein bestehendes Projekt über **„Projects“ → „Import projects“** und erstellen Sie den Schlüssel danach auf der Seite **„API Keys“**.
3. Kopieren Sie den Schlüssel und tragen Sie ihn lokal in Ihre Datei `.env` ein (siehe [Schritt 4](#schritt-4-api-schlüssel-hinterlegen)): `GEMINI_API_KEY=...`. In Binder geben Sie ihn zu Beginn jeder Sitzung verdeckt ein (siehe [Abschnitt 4](#api-schlüssel-in-binder-eingeben)); das Notebook B3.9 fragt ihn selbst ab.
4. Empfohlen: Ist der Schlüssel als „Unrestricted“ markiert, beschränken Sie ihn auf die Gemini API. Fahren Sie dazu mit der Maus über den Schlüssel, klicken Sie auf **„Add restrictions“**, wählen Sie **„Restrict to Gemini API only“** und bestätigen Sie mit **„Restrict key“**.

Die Python-Bibliothek `google-genai` liest den Schlüssel aus `GEMINI_API_KEY` oder `GOOGLE_API_KEY`. Sind beide gesetzt, hat `GOOGLE_API_KEY` Vorrang. Setzen Sie am besten nur eine der beiden Variablen.

**Was das kostenlose Kontingent bedeutet:**

- Die Zahl der Anfragen pro Minute und pro Tag ist begrenzt. Die Grenzen gelten je Projekt, nicht je Schlüssel, und das Tageskontingent wird um Mitternacht pazifischer Zeit zurückgesetzt. Die aktuellen Werte für Ihr Projekt sehen Sie unter <https://aistudio.google.com/rate-limit>. Erscheint eine Meldung wie `429 RESOURCE_EXHAUSTED`, warten Sie kurz und führen Sie die Zelle erneut aus.
- Im kostenlosen Kontingent darf Google Ihre Eingaben und die Antworten nach den Nutzungsbedingungen zur Verbesserung seiner Produkte verwenden, auch durch menschliche Prüfer. Für Nutzerinnen und Nutzer im EWR, in der Schweiz und im Vereinigten Königreich sehen die Bedingungen Abweichungen vor. Schicken Sie unabhängig davon **nur öffentliche Texte** (etwa Gesetzeswortlaute) an die API, keine Mandantendaten. Für vertrauliche Daten wäre ein kostenpflichtiges Projekt mit hinterlegter Abrechnung nötig.
- Welche Modelle kostenlos nutzbar sind, steht auf der Preisseite: <https://aistudio.google.com/docs/pricing>. Das Embedding-Modell `gemini-embedding-001` aus B3.9 gehört dazu (Stand 12/2026).

Weitere Informationen: [Dokumentation zu Google AI Studio und der Gemini API](https://aistudio.google.com/docs), insbesondere [„API keys“](https://aistudio.google.com/docs/api-key) und [„Rate limits“](https://aistudio.google.com/docs/rate-limits).

**Kosten.** Die Nutzung über die API wird nach Verbrauch abgerechnet, getrennt von einem ChatGPT- oder Gemini-Abonnement. Die Anfragen in den Kursnotebooks sind klein. Aktuelle Preise und etwaige kostenlose Kontingente finden Sie auf den Seiten der Anbieter. Setzen Sie im Konto ein Ausgabenlimit, dann kann ein Programmierfehler keine hohe Rechnung verursachen.

**Sicherheit.** Geben Sie den Schlüssel nicht weiter, laden Sie ihn nirgends hoch und schreiben Sie ihn nicht in Notebooks. Ist ein Schlüssel doch einmal öffentlich geworden, löschen Sie ihn sofort im Konto des Anbieters und erstellen einen neuen.

**Datenschutz.** Alles, was Sie an die API schicken, verlässt Ihren Rechner und wird beim Anbieter verarbeitet. Verwenden Sie in den Übungen keine Mandantendaten und keine anderen vertraulichen Informationen.

**Ohne Schlüssel** laufen alle Notebooks aus A4 außer `11_KI_und_Python.ipynb` sowie `bverfg_rag.ipynb`. Sie können den Kurs also beginnen, bevor Sie sich um einen Schlüssel kümmern.

---

## 6. Der BVerfGE-Datensatz

Im Ordner `B3 - Recherche und Belegbarkeit (RAG, Deep Research)/data/` liegt ein vorbereiteter Datensatz mit Absätzen aus Entscheidungen des Bundesverfassungsgerichts aus der amtlichen Sammlung (BVerfGE). Er ist auf zehn Dateien `bverfge_cases_part_1.pkl` bis `bverfge_cases_part_10.pkl` verteilt, zusammen rund 120 MB.

Mehrere Einheiten verwenden diesen Datensatz: das RegEx-Notebook in A4, der RAG-Teil in B3 und der Rechercheagent in B5. Die Notebooks greifen über relative Pfade auf den Ordner zu. **Verschieben oder benennen Sie die Kursordner deshalb nicht um**, sonst finden die Notebooks die Daten nicht mehr.

Die Dateien sind im Pickle-Format von `pandas` gespeichert. Öffnen Sie Pickle-Dateien grundsätzlich nur aus Quellen, denen Sie vertrauen: Eine manipulierte Datei kann beim Laden Code ausführen.

---

## 7. Häufige Probleme

**`ModuleNotFoundError: No module named '...'`**
Das Notebook läuft im falschen Kernel. Klicken Sie oben rechts auf den Kernelnamen und wählen Sie die Umgebung `.venv` (siehe [Schritt 5](#schritt-5-notebook-öffnen-und-den-kernel-wählen)). Fehlt `.venv` in der Auswahl, führen Sie im Terminal `uv sync` aus und laden das VS Code-Fenster neu (Befehlspalette → „Developer: Reload Window“).

**Meldung, dass der API-Schlüssel fehlt oder ungültig ist** (etwa `AuthenticationError`)
Prüfen Sie, ob die Datei wirklich `.env` heißt und im obersten Kursordner liegt, nicht in einem Unterordner. Nach jeder Änderung an `.env` starten Sie den Kernel neu: Schaltfläche *Neu starten* (englisch *Restart*) in der Leiste über dem Notebook. In Binder führen Sie die Zelle mit `getpass` erneut aus.

**`RateLimitError`, `insufficient_quota` oder ein Hinweis auf die Abrechnung**
Ihr Konto beim Anbieter hat kein Guthaben, keine hinterlegte Zahlungsart oder hat ein Limit erreicht. Das klären Sie in den Kontoeinstellungen des Anbieters.

**Meldung, dass ein Modell nicht existiert oder nicht verfügbar ist**
Die Anbieter benennen ihre Modelle regelmäßig um und schalten ältere ab. Ersetzen Sie den Modellnamen in der Zelle (Parameter `model=`) durch ein aktuelles Modell aus der Dokumentation des Anbieters. Wir aktualisieren die Notebooks laufend; oft behebt schon ein `git pull` das Problem.

**`FileNotFoundError` beim Laden des Datensatzes**
Ein Kursordner wurde verschoben oder umbenannt. Stellen Sie die ursprüngliche Ordnerstruktur wieder her.

**`uv` wird nicht gefunden**
Schließen Sie das Terminal nach der Installation und öffnen Sie ein neues. Hilft das nicht, starten Sie VS Code neu.

**Eine Zelle wartet scheinbar endlos**
Das Notebook `07_Funktionen.ipynb` fragt an einer Stelle mit `input()` nach Ihrem Namen. In VS Code erscheint das Eingabefeld oben in der Mitte des Fensters, in JupyterLab direkt unter der Zelle. Hängt eine Zelle aus einem anderen Grund, unterbrechen Sie sie mit der Stopp-Schaltfläche.

**Binder startet nicht**
Laden Sie die Seite nach einigen Minuten neu. Ist der kostenlose Dienst stark ausgelastet, hilft nur Warten oder der Wechsel zu Weg A.

---

## 8. Hinweise zur Nutzung

Der Code dient der Lehre. Er ist bewusst einfach gehalten, damit er nachvollziehbar bleibt, und nicht für den Einsatz in der Praxis gedacht. Antworten von Sprachmodellen können falsch sein, auch wenn sie überzeugend klingen. Prüfen Sie jede rechtliche Aussage an der Primärquelle.

Modellnamen, Preise und Funktionen der Anbieter ändern sich schnell. Die Notebooks geben den Stand ihrer letzten Bearbeitung wieder.
