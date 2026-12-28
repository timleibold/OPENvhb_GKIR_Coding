# Konzept für die Screencasts zu A4.3 und A4.4

Aufnahme und Schnitt mit Camtasia, Zielformat Full HD (1920 × 1080, 30 fps).

## Bildaufbau

Frontal in die Kamera zu sprechen ist richtig. VS Code nur im linken oberen Viertel zu zeigen, lohnt sich aber nur bei einem 4K-Monitor.

- **4K-Monitor (3840 × 2160):** Das Viertel hat genau 1920 × 1080 Pixel. In Camtasia nur diesen Bereich aufnehmen.
- **Full-HD-Monitor:** Das Viertel hat nur 960 × 540 Pixel, der Code wird beim Vergrößern unscharf. VS Code dann im Vollbild zeigen und die Kamera mittig direkt über die Bildschirmkante stellen.

## Workflow: kurze Abschnitte statt eines langen Streifens

Pro Kapitel einen eigenen Clip aufnehmen, möglichst 3 bis 6 Minuten. Bei einem Fehler kurz Pause machen, einmal klatschen und den Satz wiederholen. Der Klatscher ist später in der Tonspur zu sehen, dort wird geschnitten.

| Video | Clips |
|---|---|
| **A4.3** (58 Codezellen) | Intro · Datentypen (1.1–1.4) · Variablen und Operatoren (1.5–1.6) · Bedingungen und Schleifen (2.1–2.2) · Listen und Methoden (2.3–2.4) · Funktionen und Klassen (2.5–2.6) · Bibliotheken und RegEx (3) · Fazit |
| **A4.4** (5 Codezellen) | Intro · Erste Anfrage (1) · Zwei Modelle (2) · Verschiedene Anweisungen (3) · Tokens (4) · Fazit |

In A4.3 nicht jede Zelle gleich ausführlich durchgehen: pro Unterkapitel ein bis zwei Beispiele erklären, der Rest ist zum Selbstausprobieren.

## Vor der Aufnahme

- [ ] Camtasia-Projekt auf 1920 × 1080 und 30 fps stellen
- [ ] Bildschirm, Kamera und Mikrofon als Quellen wählen; sie landen auf getrennten Spuren, das Layout entsteht erst im Schnitt
- [ ] VS Code: Schrift deutlich vergrößern, Seitenleiste ausblenden, Zeilenumbruch einschalten
- [ ] Benachrichtigungen ausschalten
- [ ] Notebook einmal komplett testen, dann alle Ausgaben löschen und den Kernel neu starten
- [ ] **A4.4:** API-Schlüssel vorher in der `.env` hinterlegen und diese Datei während der Aufnahme nie öffnen
- [ ] Eine Minute zur Probe aufnehmen: Schriftgröße, Ton und Blickrichtung prüfen

## Während der Aufnahme

- **Blick:** bei Intro, Übergängen und Fazit in die Kamera, beim Code ruhig auf den Bildschirm
- **Ton:** Ansteckmikrofon oder nahes Mikrofon; das bringt mehr als eine bessere Kamera

## Schnitt

- **Intro und Fazit:** Kamera im Vollbild
- **Code:** Bildschirm im Vollbild, Kamerabild klein in einer Ecke ohne Code
- **Wichtige Zeilen:** heranzoomen
- **Wartezeiten:** herausschneiden, vor allem bei den Modellantworten in A4.4

## Reihenfolge

Mit A4.4 anfangen, es ist deutlich kürzer. Danach A4.3.
