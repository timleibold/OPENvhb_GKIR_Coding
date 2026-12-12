# B5: Agentische Systeme

Code zur Vertiefungslektion B5.8 des Kurses „Generative KI im Recht“. Das Notebook baut mit LangChain und einem Gemini-Modell einen kleinen Rechercheagenten, der im BVerfGE-Datensatz aus B3 sucht und seine Suchanfrage selbst umformuliert, wenn die Treffer nicht passen. Es braucht denselben Gemini-API-Schlüssel wie B3 (Anleitung in der [README des Repositorys, Abschnitt 3](../README.md#3-gemini-api-schlüssel)).

## Inhalt

| Datei | Inhalt |
|---|---|
| `B5.8_Agentic_BVerfG_RAG.ipynb` | Ein einfacher Rechercheagent: Wortsuche über rund 153.000 Absätze aus BVerfG-Entscheidungen, die Suche als Werkzeug für den Agenten, ein Zwischenspeicher mit allen Suchanfragen, Antwort mit Fundstellen wie „BVerfGE 7, 198 (205), Rn. 22.“ und deren Prüfung. |

Die Daten liegen nicht in diesem Ordner. Das Notebook lädt sie aus `../B3 - Recherche und Belegbarkeit (RAG, Deep Research)/data/`.

## Reihenfolge

Am besten nach B3.10. Dort sucht ein RAG-System in einem einzigen Durchgang; hier entscheidet der Agent selbst, ob er noch einmal sucht.
