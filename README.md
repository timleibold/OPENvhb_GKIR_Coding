# Generative KI im Recht: Begleitcode

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?urlpath=lab)

Dieses Repository enthält den Programmcode zum OPEN vhb-Kurs „Generative KI im Recht“: die Python-Grundlagen, die semantische Suche in Entscheidungen des Bundesverfassungsgerichts, einen kleinen Rechercheagenten und die Projekte zum agentischen Programmieren.

Der Code steht in **Jupyter-Notebooks** (Dateiendung `.ipynb`). Ein Notebook besteht aus Textabschnitten und Code-Zellen. Sie führen jede Code-Zelle einzeln aus und sehen das Ergebnis direkt darunter. Programmierkenntnisse brauchen Sie nicht; die Einheit A4 beginnt bei null.

**In drei Schritten loslegen**

1. Einen Arbeitsweg wählen: lokal in VS Code oder ohne Installation im Browser mit Binder ([Abschnitt 2](#2-zwei-wege-zum-arbeiten-vs-code-oder-binder)).
2. Mit A4.3 beginnen. Dieses Notebook läuft ohne Anmeldung und ohne Schlüssel.
3. Für die Notebooks mit Sprachmodell einen kostenlosen Gemini-API-Schlüssel anlegen ([Abschnitt 3](#3-gemini-api-schlüssel)).

---

## Inhalt

1. [Was liegt wo?](#1-was-liegt-wo)
2. [Zwei Wege zum Arbeiten: VS Code oder Binder](#2-zwei-wege-zum-arbeiten-vs-code-oder-binder)
3. [Gemini-API-Schlüssel](#3-gemini-api-schlüssel)
4. [Weg A: Lokal mit VS Code](#4-weg-a-lokal-mit-vs-code)
5. [Weg B: Im Browser mit Binder](#5-weg-b-im-browser-mit-binder)
6. [Der BVerfGE-Datensatz](#6-der-bverfge-datensatz)
7. [Häufige Probleme](#7-häufige-probleme)
8. [Hinweise zur Nutzung](#8-hinweise-zur-nutzung)

---

## 1. Was liegt wo?

Jede Kurseinheit hat einen eigenen Ordner. Darin liegen die Notebooks, nummeriert nach den Lektionen im Kurs, und eine README mit einer kurzen Übersicht.

```
OPENvhb_GKIR_Coding/
├── A4 - Vertiefung (Python-Grundlagen)/                      A4.3, A4.4
├── B3 - Recherche und Belegbarkeit (RAG, Deep Research)/     B3.9, B3.10 und der Datensatz (data/)
├── B5 - Agentische Systeme/                                  B5.8
├── B7 - Vertiefung (Agentisches Programmieren,Vibe Coding)/  B7.10, B7.11
├── binder/                  Einrichtung für Binder (nicht verändern)
├── .env.example             Vorlage für Ihren API-Schlüssel
├── pyproject.toml, uv.lock  Paketliste für die lokale Einrichtung
└── README.md                diese Anleitung
```

Die Spalte „Braucht“ nennt, was ein Notebook außer Python voraussetzt. Über „Starten“ öffnen Sie es direkt im Browser ([Abschnitt 5](#5-weg-b-im-browser-mit-binder)).

| Notebook | Worum es geht | Braucht | |
|---|---|---|---|
| **A4: Python-Grundlagen** | | | |
| `A4.3_Grundlagen_von_Python` | Datentypen, Variablen und Operatoren; Bedingungen, Schleifen, Funktionen und Klassen; Bibliotheken, Gesetzestext von einer Webseite laden, BVerfGE-Zitate mit regulären Ausdrücken finden | Internet (nur Teil 3) | [Starten](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FA4.3_Grundlagen_von_Python.ipynb) |
| `A4.4_Sprachmodelle_aus_Python_ansprechen` | API-Schlüssel anlegen, ein Sprachmodell aus Python ansprechen, Modelle und Anweisungen vergleichen; Text in Tokens zerlegen | Gemini-Schlüssel | [Starten](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?labpath=A4%20-%20Vertiefung%20%28Python-Grundlagen%29%2FA4.4_Sprachmodelle_aus_Python_ansprechen.ipynb) |
| **B3: Recherche und Belegbarkeit** | | | |
| `B3.9_Vektorsemantischer_Aehnlichkeitsvergleich` | Texte als Vektoren, semantische Suche in 30 BGB-Normen | Gemini-Schlüssel | [Starten](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?labpath=B3%20-%20Recherche%20und%20Belegbarkeit%20%28RAG%2C%20Deep%20Research%29%2FB3.9_Vektorsemantischer_Aehnlichkeitsvergleich.ipynb) |
| `B3.10_BVerfG_RAG` | Ein einfaches RAG-System über rund 97.000 Absätze aus BVerfG-Entscheidungen | Gemini-Schlüssel | [Starten](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?labpath=B3%20-%20Recherche%20und%20Belegbarkeit%20%28RAG%2C%20Deep%20Research%29%2FB3.10_BVerfG_RAG.ipynb) |
| **B5: Agentische Systeme** | | | |
| `B5.8_Agentic_BVerfG_RAG` | Ein Agent recherchiert im BVerfGE-Datensatz und formuliert seine Suche selbst um | Gemini-Schlüssel | [Starten](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?labpath=B5%20-%20Agentische%20Systeme%2FB5.8_Agentic_BVerfG_RAG.ipynb) |
| **B7: Agentisches Programmieren** | | | |
| `B7.10_Fristrechner` | Ein Coding-Agent baut einen Fristrechner für das Verwaltungsrecht | Coding-Agent | nur lokal |
| `B7.11_Korrekturtool` | Ein Coding-Agent baut ein Korrekturtool für Word-Dokumente | Coding-Agent, Gemini-Schlüssel oder Ollama | nur lokal |

Für B7 brauchen Sie einen kostenpflichtigen Coding-Agenten wie Claude Code oder OpenAI Codex, der in Ihrem Kursordner arbeitet; in Binder geht das nicht. Für das Bestehen des Kurses ist B7 nicht erforderlich.

---

## 2. Zwei Wege zum Arbeiten: VS Code oder Binder

| | **Weg A: VS Code** (empfohlen) | **Weg B: Binder** |
|---|---|---|
| Einrichtung | einmalig, etwa 15 bis 30 Minuten | keine, ein Klick genügt |
| Wo läuft der Code? | auf Ihrem Rechner | auf einem öffentlichen Server, bedient im Browser |
| Ihre Änderungen | bleiben gespeichert | gehen am Ende der Sitzung verloren, wenn Sie sie nicht herunterladen |
| API-Schlüssel | einmal in einer Datei hinterlegt | in jeder Sitzung neu eingeben |
| Coding-Agenten (B7) | ja | nein |

Wer sich die Einrichtung zunächst sparen möchte, beginnt mit Binder und wechselt später zu VS Code.

---

## 3. Gemini-API-Schlüssel

Die Notebooks A4.4, B3.9, B3.10 und B5.8 schicken Anfragen an Sprachmodelle von Google (Gemini). Dafür brauchen Sie einen **API-Schlüssel**: eine lange Zeichenfolge, mit der sich Ihr Programm bei Google ausweist. Für den Kurs genügt das kostenlose Kontingent; Sie brauchen nur ein Google-Konto und keine Zahlungsart.

### Schlüssel anlegen

1. Öffnen Sie <https://aistudio.google.com/apikey> und melden Sie sich mit Ihrem Google-Konto an. Beim ersten Aufruf bestätigen Sie die Nutzungsbedingungen.
2. Neue Konten erhalten automatisch ein Projekt und oft schon einen ersten Schlüssel. Sonst klicken Sie auf **„Create API key“** und wählen ein Projekt aus oder legen eines an.
   Wer Google Cloud schon nutzt, importiert zuerst ein Projekt über **„Projects“ → „Import projects“** und erstellt den Schlüssel dann auf der Seite **„API Keys“**.
3. Kopieren Sie den Schlüssel. Wo Sie ihn eintragen, hängt vom Arbeitsweg ab: in VS Code in die Datei `.env` ([Abschnitt 4, Schritt 4](#schritt-4-api-schlüssel-hinterlegen)), in Binder in das Eingabefeld, das das Notebook anzeigt ([Abschnitt 5](#5-weg-b-im-browser-mit-binder)).
4. Empfohlen: Steht beim Schlüssel „Unrestricted“, beschränken Sie ihn auf die Gemini API. Fahren Sie mit der Maus über den Schlüssel, klicken Sie auf **„Add restrictions“**, wählen Sie **„Restrict to Gemini API only“** und bestätigen Sie mit **„Restrict key“**.

### Was Sie wissen sollten

- **Sicherheit.** Wer Ihren Schlüssel kennt, kann in Ihrem Namen Anfragen stellen. Geben Sie ihn nicht weiter und schreiben Sie ihn nie als Text in ein Notebook. Ist er doch einmal öffentlich geworden, löschen Sie ihn in AI Studio und legen einen neuen an.
- **Datenschutz.** Alles, was Sie an die API schicken, wird bei Google verarbeitet. Im kostenlosen Kontingent darf Google Eingaben und Antworten nach seinen Nutzungsbedingungen auch zur Verbesserung seiner Produkte verwenden, auch durch menschliche Prüfer; für Nutzer im EWR, in der Schweiz und im Vereinigten Königreich sehen die Bedingungen Abweichungen vor. Schicken Sie deshalb nur öffentliche Texte an die API, nie Mandantendaten.
- **Grenzen.** Die Zahl der Anfragen pro Minute und pro Tag ist begrenzt. Die Grenzen gelten je Projekt und werden um Mitternacht pazifischer Zeit zurückgesetzt; Ihre aktuellen Werte sehen Sie unter <https://aistudio.google.com/rate-limit>. Erscheint `429 RESOURCE_EXHAUSTED`, warten Sie kurz und führen die Zelle erneut aus.
- **Kosten.** Für das kostenlose Kontingent brauchen Sie keine Zahlungsart. Welche Modelle kostenlos nutzbar sind, steht auf der [Preisseite](https://aistudio.google.com/docs/pricing).

> **Stand: 12/2026:** Die Notebooks verwenden `gemini-embedding-2` für Vektoren sowie `gemini-3.5-flash-lite` und `gemini-3.6-flash` für Antworten. Das Embedding-Modell und `gemini-3.6-flash` gehören zum kostenlosen Kontingent; den aktuellen Stand zeigt die Preisseite.

---

## 4. Weg A: Lokal mit VS Code

Sie richten drei Programme ein: **VS Code** als Arbeitsumgebung, **Git** zum Herunterladen und Aktualisieren des Repositorys und **uv**, das Python und alle benötigten Pakete installiert. Eine eigene Python-Installation brauchen Sie nicht.

### Schritt 1: Programme installieren

- **VS Code:** <https://code.visualstudio.com> herunterladen und installieren. Danach in VS Code links die Erweiterungen öffnen (`Strg + Umschalt + X`, Mac: `Cmd + Umschalt + X`) und die Erweiterungen **Python** und **Jupyter** von Microsoft installieren.
- **Git:** Auf dem Mac meist schon vorhanden; prüfen Sie es im Terminal mit `git --version`. Unter Windows laden Sie Git unter <https://git-scm.com/downloads> und übernehmen die Voreinstellungen.
- **uv:** im Terminal installieren. In VS Code öffnen Sie es über *Terminal → Neues Terminal*.

macOS und Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Schließen Sie das Terminal danach und öffnen Sie ein neues. `uv --version` zeigt, ob die Installation geklappt hat.

### Schritt 2: Repository herunterladen

Wechseln Sie im Terminal in den Ordner, in dem der Kursordner liegen soll (zum Beispiel mit `cd Documents`), und führen Sie aus:

```bash
git clone https://github.com/timleibold/OPENvhb_GKIR_Coding.git
```

Öffnen Sie dann in VS Code *Datei → Ordner öffnen…* und wählen Sie `OPENvhb_GKIR_Coding`. Fragt VS Code, ob Sie den Autoren vertrauen, antworten Sie mit „Ja“; sonst liest VS Code später Ihren Schlüssel nicht.

### Schritt 3: Python-Umgebung einrichten

Im Terminal von VS Code, das jetzt im Kursordner steht:

```bash
uv sync
```

uv legt im Kursordner den Unterordner `.venv` an, eine eigene Python-Installation nur für diesen Kurs, und installiert dort alle Pakete. Beim ersten Mal dauert das einige Minuten.

### Schritt 4: API-Schlüssel hinterlegen

1. Kopieren Sie die Datei `.env.example` und nennen Sie die Kopie `.env` (mit Punkt am Anfang, ohne Endung). Am einfachsten geht das in VS Code: Rechtsklick auf `.env.example` → *Kopieren*, Rechtsklick in den Ordner → *Einfügen*, dann umbenennen.
2. Tragen Sie Ihren Schlüssel hinter dem Gleichheitszeichen ein, ohne Anführungszeichen und Leerzeichen: `GEMINI_API_KEY=...`
3. Speichern Sie die Datei.

Git ignoriert die Datei `.env`; Ihr Schlüssel landet also nicht auf GitHub.

### Schritt 5: Notebook öffnen und Kernel wählen

Öffnen Sie links im Explorer ein Notebook, etwa `A4 - Vertiefung (Python-Grundlagen)/A4.3_Grundlagen_von_Python.ipynb`. Klicken Sie oben rechts auf **„Kernel auswählen“** (*Select Kernel*), dann auf *Python-Umgebungen* und auf den Eintrag mit **`.venv`**. Der Kernel ist das Python-Programm, das Ihre Zellen ausführt.

Eine Zelle führen Sie mit dem Dreieck links neben ihr oder mit `Umschalt + Enter` aus.

### Aktualisierungen holen

Wir ergänzen und korrigieren das Repository während des Kurses. Neue Inhalte holen Sie im Terminal mit:

```bash
git pull
```

Danach einmal `uv sync`, falls sich die Paketliste geändert hat. Damit es keine Konflikte gibt, experimentieren Sie am besten in einer Kopie eines Notebooks (Rechtsklick → *Kopieren* → *Einfügen*, etwa als `A4.3_meine_Version.ipynb`). Meldet Git trotzdem einen Konflikt, verwerfen Sie Ihre Änderungen an der Originaldatei und führen `git pull` erneut aus:

```bash
git checkout -- "<Pfad zur Datei>"
```

---

## 5. Weg B: Im Browser mit Binder

[Binder](https://mybinder.org) startet das Repository auf einem öffentlichen Server und öffnet es in **JupyterLab** im Browser. Sie installieren nichts und brauchen kein Konto.

- **Ganzes Repository starten:** [![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/timleibold/OPENvhb_GKIR_Coding.git/HEAD?urlpath=lab)
- **Einzelnes Notebook starten:** über „Starten“ in der Tabelle in [Abschnitt 1](#1-was-liegt-wo).

Der Start dauert meist ein bis zwei Minuten, nach einer Änderung am Repository auch zehn Minuten oder länger. In JupyterLab öffnet ein Doppelklick im Dateibaum links ein Notebook; `Umschalt + Enter` führt eine Zelle aus.

**Den Schlüssel geben Sie in Binder in jeder Sitzung neu ein.** Die Notebooks fragen ihn selbst ab und zeigen dafür ein Eingabefeld; die Eingabe bleibt verdeckt und wird nicht gespeichert. Legen Sie in Binder keine `.env`-Datei an, denn der Server gehört nicht Ihnen.

Was Sie sonst wissen müssen:

- **Nichts bleibt gespeichert.** Die Sitzung endet, wenn Sie den Tab schließen oder eine Weile nichts tun. Wollen Sie Ihre Arbeit behalten, laden Sie das Notebook vorher herunter: Rechtsklick auf die Datei → *Download*. Über den Pfeil nach oben über dem Dateibaum laden Sie es in einer neuen Sitzung wieder hoch.
- **Wenig Rechenleistung.** Binder ist kostenlos und hat wenig Arbeitsspeicher. Schlägt der Start fehl, versuchen Sie es einige Minuten später erneut.

---

## 6. Der BVerfGE-Datensatz

Im Ordner `B3 - Recherche und Belegbarkeit (RAG, Deep Research)/data/` liegen Absätze aus Entscheidungen des Bundesverfassungsgerichts. A4.3, B3.10 und B5.8 verwenden diesen Datensatz.

### Herkunft

Texte, Randnummern, Daten und Aktenzeichen stammen von der Website des Bundesverfassungsgerichts, aus dem Verzeichnis der [amtlichen Sammlung](https://www.bundesverfassungsgericht.de/DE/Entscheidungen/EntscheidungenAusDerAmtlichenSammlung/entscheidungenAusDerAmtlichenSammlung_node.html). Code und Dokumentation der Aufbereitung stehen in `B3 - Recherche und Belegbarkeit (RAG, Deep Research)/datenbeschaffung/`.

Kurztitel, Seitenzahlen und Gliederung (Tatbestand, Entscheidungsgründe) sind, soweit vorhanden, aus der Sammlung **Das Fallrecht (DFR)** ergänzt, hrsg. v. A. Tschentscher, <https://www.servat.unibe.ch/dfr/>. Von dort stammen auch BVerfGE 34, 269 (Soraya) und wenige Textstellen, die auf der Website des Gerichts fehlen; die [README der Datenbeschaffung](B3%20-%20Recherche%20und%20Belegbarkeit%20(RAG,%20Deep%20Research)/datenbeschaffung/README.md) führt sie einzeln auf. Für Zitate maßgeblich bleibt die amtliche Sammlung.

### Umfang und Aufbau

| | |
|---|---|
| Entscheidungen | 1.016 aus den Bänden 1 bis 173 der amtlichen Sammlung (BVerfGE), fast alle ab 1990; aus der Zeit davor nur 11 |
| Zeitraum | 09.09.1951 bis 01.10.2025 |
| Absätze | 97.027, je Absatz eine Zeile |
| Dateien | `bverfge_cases_part_1.pkl` bis `bverfge_cases_part_10.pkl`, zusammen rund 240 MB |

Jede Datei ist eine pandas-Tabelle und lässt sich mit `pd.read_pickle` laden. Die wichtigsten Spalten:

| Spalte | Inhalt | Beispiel |
|---|---|---|
| `Titel` | Kurzname der Entscheidung | Feuerwehrabgabe |
| `Datum` | Datum der Entscheidung | 20.05.1959 |
| `Aktenzeichen` | Aktenzeichen | 1 BvL 1, 7/58 |
| `Fundstelle_Seite` | Fundstelle mit der Seite des Absatzes; bei rund 20 % der Absätze nur die Anfangsseite der Entscheidung | BVerfGE 120, 274 (325) |
| `Randnummer` | Randnummer des Absatzes | 238 |
| `Text` | Text des Absatzes | |
| `Text-Embeddings` | fertiger Vektor des Absatzes für B3.10, erzeugt mit `gemini-embedding-2` (768 Dimensionen) | |

### Rechtliches

Gerichtsentscheidungen und amtlich verfasste Leitsätze genießen als amtliche Werke keinen urheberrechtlichen Schutz (§ 5 Abs. 1 UrhG). Rechte können aber an der Aufbereitung und an der Sammlung als Datenbank bestehen (§§ 87a ff. UrhG); DFR beansprucht solche Rechte für seine Editionsarbeit und begrüßt die unentgeltliche Nutzung für Wissenschaft und Bildung. Wegen der aus DFR ergänzten Angaben verwenden Sie den Datensatz bitte nur für den Kurs und für eigene nicht kommerzielle Lehr- und Forschungszwecke, und veröffentlichen Sie ihn nicht an anderer Stelle.

### Bitte beachten

- **Ordner nicht verschieben oder umbenennen.** Die Notebooks finden die Daten über relative Pfade.
- **Pickle-Dateien nur aus vertrauenswürdigen Quellen öffnen.** Eine manipulierte Datei kann beim Laden Code ausführen.

---

## 7. Häufige Probleme

| Meldung oder Problem | Ursache und Lösung |
|---|---|
| `ModuleNotFoundError: No module named '...'` | Das Notebook läuft im falschen Kernel. Oben rechts den Kernel `.venv` wählen ([Schritt 5](#schritt-5-notebook-öffnen-und-kernel-wählen)). Fehlt `.venv`, im Terminal `uv sync` ausführen und VS Code neu laden (Befehlspalette → „Developer: Reload Window“). |
| Der Schlüssel fehlt oder ist ungültig (`API key not valid`, `PERMISSION_DENIED`) | Heißt die Datei wirklich `.env` und liegt sie im obersten Kursordner? Nach jeder Änderung an `.env` den Kernel neu starten (Schaltfläche *Neu starten* über dem Notebook). In Binder die Zelle mit der Schlüsselabfrage erneut ausführen und den Schlüssel neu eingeben. |
| `429 RESOURCE_EXHAUSTED` | Das kostenlose Kontingent ist für den Moment aufgebraucht. Kurz warten und die Zelle erneut ausführen; ist das Tageskontingent erschöpft, am nächsten Tag weitermachen. |
| Ein Modell existiert nicht oder ist nicht verfügbar (`404 NOT_FOUND`) | Google benennt Modelle regelmäßig um und schaltet ältere ab. Oft hilft schon `git pull`; sonst den Namen bei `model=` durch ein aktuelles Modell von der [Modellseite](https://aistudio.google.com/docs/models) ersetzen. |
| `FileNotFoundError` beim Laden des Datensatzes | Ein Kursordner wurde verschoben oder umbenannt. Die ursprüngliche Ordnerstruktur wiederherstellen. |
| `uv` wird nicht gefunden | Das Terminal nach der Installation schließen und ein neues öffnen; hilft das nicht, VS Code neu starten. |
| Eine Zelle wartet scheinbar endlos | Das Notebook wartet auf eine Eingabe, etwa in A4.3 auf Ihren Namen oder auf den API-Schlüssel. Das Eingabefeld erscheint in VS Code oben in der Mitte des Fensters, in JupyterLab unter der Zelle. Hängt eine Zelle aus anderem Grund, mit der Stopp-Schaltfläche unterbrechen. |
| Binder startet nicht | Nach einigen Minuten neu laden. Ist der kostenlose Dienst ausgelastet, hilft nur Warten oder Weg A. |

---

## 8. Hinweise zur Nutzung

Der Code dient der Lehre. Er ist bewusst einfach gehalten, damit er nachvollziehbar bleibt, und nicht für den Einsatz in der Praxis gedacht. Antworten von Sprachmodellen können falsch sein, auch wenn sie überzeugend klingen; das gilt auch für die Fundstellen, die sie nennen. Prüfen Sie jede rechtliche Aussage an der Primärquelle.

Modellnamen, kostenlose Kontingente und Funktionen ändern sich schnell. Die Notebooks geben den Stand ihrer letzten Bearbeitung wieder.
