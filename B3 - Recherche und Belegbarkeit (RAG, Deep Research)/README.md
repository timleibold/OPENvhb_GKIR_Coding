# B3: Recherche und Belegbarkeit (RAG)

Code zu den Vertiefungslektionen B3.9 und B3.10 des Kurses „Generative KI im Recht“. Beide Notebooks verwenden das Embedding-Modell `gemini-embedding-2` von Google mit 768 Dimensionen und brauchen einen Gemini-API-Schlüssel (Anleitung in der [README des Repositorys, Abschnitt 3](../README.md#3-gemini-api-schlüssel)).

## Inhalt

| Datei | Inhalt |
|---|---|
| `B3.9_Vektorsemantischer_Aehnlichkeitsvergleich.ipynb` | Texte in Vektoren umwandeln, Kosinus-Ähnlichkeit, semantische Suche über 30 Normen des BGB. Bereitet B3.10 vor und nutzt dieselbe Suchfunktion. |
| `B3.10_BVerfG_RAG.ipynb` | Ein einfaches RAG-System: Suche über rund 97.000 Absätze aus BVerfG-Entscheidungen, Prompt mit Fundstellen, Antwort durch ein Sprachmodell von Google mit Zitaten wie „(vgl. BVerfGE 120, 274 (325), Rn. 238)“, Prüfung der Antwort und eine kleine Oberfläche zum Ausprobieren. |
| `data/bverfge_cases_part_*.pkl` | Der BVerfGE-Datensatz in zehn Teilen als pandas-Tabellen, je Absatz mit Fundstelle, Randnummer, Aktenzeichen, Text und dem fertigen Vektor in der Spalte `Text-Embeddings`. Herkunft und Hinweise zur Nutzung: [README des Repositorys, Abschnitt 6](../README.md#6-der-bverfge-datensatz). |

Die Vektoren in der Spalte `Text-Embeddings` sind vorab erzeugt. Sie müssen sie nicht selbst berechnen; das dauert für den ganzen Datensatz lange und kostet einige Dollar.

## Reihenfolge

Erst B3.9, dann B3.10. Was B3.9 an 30 Normen zeigt, wendet B3.10 auf den ganzen Datensatz an.
