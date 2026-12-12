# B7: Agentisches Programmieren und Vibe Coding

Projekte zur Vertiefungseinheit B7 des Kurses „Generative KI im Recht“. In beiden Notebooks schreibt nicht Sie den Code, sondern ein Coding-Agent wie Claude Code oder OpenAI Codex. Die Notebooks enthalten den Auftrag an den Agenten, Hinweise zur Prüfung des Ergebnisses und eine Zelle, in die der Agent die Startzeilen des fertigen Programms schreibt.

Für diese Einheit brauchen Sie den lokalen Weg über VS Code (Weg A in der [README des Repositorys](../README.md#2-zwei-wege-zum-arbeiten-vs-code-oder-binder)) und einen kostenpflichtigen Coding-Agenten. Für das Bestehen des Kurses sind die Projekte nicht erforderlich; die Screencasts zeigen jeweils den ganzen Ablauf.

## Inhalt

| Datei | Inhalt |
|---|---|
| `B7.10_Fristrechner.ipynb` | Ein einfaches Werkzeug: Der Agent baut einen Rechner für die Widerspruchs- und die Klagefrist im Verwaltungsrecht mit Oberfläche. Mit vier nachgerechneten Testfällen zur Prüfung. |
| `B7.11_Korrekturtool.ipynb` | Ein komplexeres Programm: Der Agent baut ein Korrekturtool, das Word-Dokumente mit einem Sprachmodell korrigiert und die Änderungen als Word-Änderungsverfolgung ausgibt; in einer Abwandlung mit einem lokalen Sprachmodell über Ollama. Braucht einen Gemini-API-Schlüssel oder Ollama. |

Die Programme, die der Agent baut, legt er als `.py`-Dateien in diesem Ordner ab.

## Reihenfolge

Erst B7.10, dann B7.11. Der Fristrechner zeigt den Ablauf an einem überschaubaren Programm: Auftrag formulieren, Ergebnis prüfen, nachbessern. Das Korrekturtool wendet dasselbe Vorgehen auf ein Programm mit mehreren Dateien, einer API und einem lokalen Modell an.
