# Abschnitt 6 – Beispiel-RAG-Workflow anhand von Entscheidungen des BVerfG

Abschließender, praktischer Abschnitt des Moduls „Prompt Engineering und RAG" (siehe [Modulübersicht](course/B%20-%20KI%20im%20Recht%20anwenden/B1%20-%20Prompt%20bzw.%20Kontext%20Engineering/README.md)): Ein vollständiger RAG-Workflow wird am Beispiel von Entscheidungen des Bundesverfassungsgerichts aus der amtlichen Sammlung (BVerfGE) demonstriert.

## Lernzeit

ca. 45 Minuten

## Lernziele

Nach Abschluss dieses Abschnitts können Sie:

- die zuvor einzeln behandelten Bausteine (Chunking, Embeddings, semantische Suche, RAG-Prompting) an einem durchgängigen Beispiel nachvollziehen,
- einen einfachen RAG-Workflow in Python anhand eines vorbereiteten Datensatzes nachvollziehen,
- eine vom RAG-System generierte Antwort anhand der zugrundeliegenden Urteilsabsätze kritisch prüfen.

## Verwendete Materialien

- `bverfg_rag.ipynb` – Notebook mit dem Beispiel-Workflow
- `data/` – vorbereiteter Datensatz mit BVerfGE-Urteilsabsätzen (aufgeteilt in zehn Dateien `bverfge_cases_part_*.pkl`)
- `Screencast.md` – Konzept für die Video-Demonstration des Workflows

## Bezug zu anderen Modulen

Der hier verwendete Datensatz wird auch in Modul 04 (RegEx-Teil des Python-Moduls, zur Extraktion von BVerfGE-Zitaten) und in Modul 09 (Vibe Coding, als Grundlage für den Rechts-Rechercheagenten) wiederverwendet.

## Status

Datensatz und Grundgerüst-Notebook liegen bereits vor; die didaktische Aufbereitung (Screencast, begleitender Text) steht noch aus (siehe `Screencast.md`).
