---
title: Einführung in Python
type: lesson
module: 4
duration: 30
status: draft
tags:
  - grundlagen
  - Python
  - Datentypen
  - Virtual_Environment
---
### Ideen von TL
Sinnvoll, codemäßig darzustellen: 
- Datentypen, EInführung in Python
- Wie kann ich auf LLMs in Python zugreifen? (zeigen, wie das mit API-Key läuft und mti Lokalen LLMs über Ollama in Python. Alternativen aufzeigen wie die Ollama App oder LM Studio)
- 




## Lernziele

Nach Abschluss dieses Moduls können Sie:

- grundlegende Datentypen und Strukturen in Python benennen und einfache Beispiele nachvollziehen,
- den Unterschied zwischen Frontend und Backend sowie zwischen API-Zugriff und lokalem Hosting von KI-Modellen einordnen,
- eine Python-Entwicklungsumgebung mit `uv` einrichten und verwalten,
- ​<!--c:rtekl-->den Zweck regulärer Ausdrücke (RegEx) zur Mustersuche in Texten erklären und ein einfaches Pattern nachvollziehen, <!--/c:rtekl-->
- typische Anwendungsbereiche von RegEx in der Arbeit mit juristischen Texten benennen (z. B. Zitationsparsing),
- ein RegEx-Pattern mithilfe eines KI-Coding-Agenten ("Vibe Coding") erzeugen und dessen Ergebnis überprüfen, statt die Syntax selbst im Detail zu erlernen.
<!--co:rtekl by:Tim at:2026-10-18T13:30:22.593Z status:open quote:"den Zweck regulärer Ausdrücke (RegEx) zur Mustersuche in Texten erklären und ein einfaches Pattern nachvollziehen,"
Tim (2026-10-18T13:30:22.593Z): tl@tl: überlegen, RegEx komplett rauszuschmeißen --​> hat eigentlich keinen wirklichen Wert
-->

## Lernpfad

1. Warum Python? Grundlegende Datentypen, Frontend/Backend, Verwaltung von Entwicklungsumgebungen mit `uv`
2. Notebooks `00`–`09`: Python-Grundlagen (Datentypen, Methoden, Operatoren, Variablen, Kontrollstrukturen, Schleifen, Listen, Funktionen, Bibliotheken, Objektorientierung)
3. Informationsextraktion mit RegEx (Notebook `10`): Zitationsparsing von BVerfGE-Fundstellen anhand des Datensatzes aus Modul 03
4. KI und Python (Notebook `11`): Zusammenführung — Python als Werkzeug zur Einbindung von KI-Modellen
5. Screencast: Einführung in Python

## I. Warum Python?

- Führende Programmiersprache im Bereich Machine Learning und KI
- Umfassendes Ökosystem an Modulen und Libraries
	- Sämtliche wichtigen Bibliotheken sind verfügbar, z. B. `requests`, `pandas`, `PyTorch`, `TensorFlow` und `matplotlib`
	- Einfache Implementierung
	- Viele Bibliotheken sind Open Source und frei verfügbar
- Geeignet für objektorientierte Programmierung
	- Ermöglicht eine modulare und damit wiederverwendbare Art der Programmierung


## II. Grundlegende Datentypen

| **Name**       | **Bezeichnung** | **Beschreibung / Beispiel**                                                                                                                                       |
| -------------- | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Integer        | `int`           | Ganze Zahlen, z. B. `3`, `30`, `300`                                                                                                                              |
| Floating Point | `float`         | Gleitkommazahlen, z. B. `2.3`, `4.3`                                                                                                                              |
| String         | `str`           | Zeichenkette, z. B. `"hello"`, `"23"`                                                                                                                             |
| List           | `list`          | Veränderbare, geordnete Sammlung von Objekten, z. B. `[10, "hello", 22.03]`                                                                                       |
| Dictionary     | `dict`          | Sammlung von Schlüssel-Wert-Paaren, z. B. `{"name": "Tim", "age": 27}`. Der `key` kann z. B. ein String sein; der `value` kann unterschiedliche Datentypen haben. |
| Tuple          | `tuple`         | Wie eine Liste, jedoch mit unveränderlichem Inhalt, z. B. `("a", "b")`                                                                                            |
| Set            | `set`           | Ungeordnete Sammlung eindeutiger Objekte. Jedes Element kann nur einmal vorkommen, z. B. `{10, "hello", 22.3}`                                                    |
| Boolean        | `bool`          | Wahrheitswerte: `True` oder `False`                                                                                                                               |


## III. Implementierung von KI-Modellen in Python-Programmen

### 1. Zwei Arten von Modellen im Bereich der Sprachverarbeitung

- **Generative Sprachmodelle** → erzeugen Text
- **Embedding-Modelle** → erzeugen Vektorrepräsentationen von Texten

### 2. Zwei Möglichkeiten des Zugriffs

- **Zugriff über eine API (Application Programming Interface)**
  - möglich bei Closed-Source- und Open-Source-Modellen
- **Lokales Hosting eines Modells**
  - insbesondere bei frei verfügbaren bzw. Open-Source-Modellen möglich


## IV. Frontend und Backend

| **Begriff**  | **Beschreibung**                                                                                                                                                                             | **Typische Sprachen / Technologien**             |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| **Frontend** | Der Teil einer Anwendung, mit dem Nutzer direkt interagieren. Dazu gehören z. B. Benutzeroberflächen, Eingabefelder, Buttons und die Darstellung von Ergebnissen.                            | HTML, CSS, JavaScript; Frameworks wie React, Vue |
| **Backend**  | Der Teil einer Anwendung, der im Hintergrund arbeitet. Es verarbeitet Anfragen, führt Programmlogik aus, greift auf Datenbanken oder andere Dienste zu und stellt dem Frontend Daten bereit. | Python, Java, JavaScript/TypeScript, C#, Go etc. |

> **Merksatz:**  
> **Frontend** = Interaktion und Darstellung für den Nutzer  
> **Backend** = Verarbeitung, Daten und Logik im Hintergrund


## V. Verwaltung von Entwicklungsumgebungen mit `uv`

### 1. Was ist `uv`?

- Werkzeug zur Verwaltung von Python, Python-Paketen und Projektumgebungen
- Die Installation erfolgt über einen kurzen Befehl im Terminal bzw. in PowerShell → siehe Anleitung im WueCampus-Kursraum
- Nach der Installation kann mit folgendem Befehl überprüft werden, ob `uv` korrekt eingerichtet wurde:

  `uv --version`

- Bei Bedarf kann über `uv` auch Python selbst installiert werden:

  `uv python install`


### 2. Was ist eine virtuelle Umgebung?

Eine **virtuelle Umgebung** (`.venv`) isoliert die Python-Pakete eines Projekts vom restlichen System. Dadurch kann jedes Projekt eigene Versionen von Python-Bibliotheken verwenden, ohne dass Konflikte mit anderen Projekten entstehen.

Mit **`uv`** lassen sich solche Umgebungen und die benötigten Pakete komfortabel verwalten. Bei einem bestehenden Projekt genügt in der Regel `uv sync`: Der Befehl erstellt bei Bedarf die virtuelle Umgebung und installiert die im Projekt definierten Abhängigkeiten. Anschließend kann die Umgebung aktiviert und für die Arbeit mit Python oder Jupyter Notebooks verwendet werden.


### 3. Die Benutzung von `uv`

| **Aufgabe**                                                                            | **Befehl im Terminal**       |
| -------------------------------------------------------------------------------------- | ---------------------------- |
| Zum Projektordner navigieren                                                           | `cd <Projektpfad>`           |
| Projektumgebung mit den in `pyproject.toml` definierten Abhängigkeiten synchronisieren | `uv sync`                    |
| Virtuelle Python-Umgebung erstellen                                                    | `uv venv`                    |
| `ipykernel` in der virtuellen Umgebung installieren                                    | `uv pip install ipykernel`   |
| Virtuelle Umgebung aktivieren (macOS / Linux)                                          | `source .venv/bin/activate`  |
| Virtuelle Umgebung aktivieren (Windows PowerShell)                                     | `.venv\Scripts\Activate.ps1` |

> **Hinweis:** Bei einem bereits bestehenden `uv`-Projekt ist `uv sync` in der Regel der wichtigste Befehl. Er erstellt bei Bedarf die virtuelle Umgebung und installiert die für das Projekt definierten Abhängigkeiten.