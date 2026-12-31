# Übergabe: BO3 PS3 60 FPS (Stand 31.12.2026)

Diese Datei ist der Einstieg für jeden, der hier weiterarbeitet, auch für KI-Assistenten. Antworten an TEE auf Deutsch, Code und Commits auf Englisch.

## Ziel
*Call of Duty: Black Ops III* auf der PS3 (BLES02166, 1.07) soll mit 60 FPS laufen, durch einen Patcher für das eigene Spiel. Zuerst Zombies (Shadows of Evil, allein, offline), später Mehrspieler und HEN. **Das Bild bleibt gleich:** Es wird nichts Sichtbares entfernt.

## Stand (Runde 20, volle Horde, FPS)
| Takt GPU/VRAM | Szene | Original | Version 19 | Vorabfassung 20 (bo3zmt36s) |
|---|---|---|---|---|
| 700/850 | ruhig | 38,8 | 51,2 | 60,1 |
| 700/850 | Dauerfeuer | 28,6 | 38,3 | 56,2 |
| 500/650 | ruhig | 32,4 | 43,2 | 55,9 |
| 500/650 | Dauerfeuer | 27,1 | 36,1 | 48,7 |

Bei 500/650 begrenzt der Grafikchip, bei 700/850 im Dauerfeuer der Hauptthread (etwa 1,1 ms zu viel). Version 20 ist **nicht fertig**.

## Lesen, in dieser Reihenfolge
1. `dev/WEITER.md`: was fertig ist, was repariert werden muss, was als Nächstes gemessen wird
2. `dev/TECHNIK.md`: wie das Spiel arbeitet, alle Messwerte, was nichts gebracht hat
3. `dev/build/wf1/part_format.md`: wie ein Teil aufgebaut ist
4. Meldetafeln, nur zum Nachschlagen: `dev/build/wf1/READY2.md` (Prozessor), `dev/build/wf2/READY.md` (Grafik)

## Was hier liegt und was fehlt
- `dev/src`: Werkzeuge (Bauen, Messen, Mess-Plugin `auto.c`). `dev/build/live/t36a.json`: Rezept der Vorabfassung 20. `dev/build/wf1` und `wf2`: Quellen der einzelnen Teile.
- `dev/logs/user107_tee107_0408.txt`: TEEs eigene Messwerte mit Version 19 bei 900/1000, noch **nicht ausgewertet**.
- **Es fehlen alle Spieldaten:** EBOOT, SPE-Programme (`.bin`), Speicherabbilder, aufgenommene Bilder, daraus übersetzte Programme und einige Listen mit längeren Spielstücken. Deshalb lässt sich die Fassung **aus diesem Repo allein nicht bauen**. Vollständig ist nur der Projektordner auf TEEs PC. Am besten direkt dort arbeiten.
- PC-Pfade und Adressen sind durch Namen wie `@BO3@` ersetzt. In einer frischen Kopie einmal `python dev/setup_dev.py` ausführen, die Hilfe steht im Skript.

## Nächste Schritte
1. TEEs Messwerte auswerten und berichten.
2. Drei Reparaturen: Lampen (`lamps`), Effekte ohne Tiefenkopie (`nd`), eigene Dreieckslisten (`models`). Einzelheiten in `WEITER.md`.
3. Vorabfassung 20 auf die Testkonsole, die Reihe `dev/logs/queue_0407_rest.txt` ab Zeile 194 messen.
4. Nur Teile einbauen, die gemessen **und** gegengeprüft sind. Danach bauen, mehrmals neu starten, zweite Karte, Tod und neues Match, eine Stunde Dauerlauf.

## Feste Regeln
- **Zwei Konsolen:** Gearbeitet wird nur auf der Testkonsole. Auf TEEs Hauptkonsole passiert nichts ohne ausdrückliches Ja. Adressen wechseln, vorher fragen.
- **Takt:** nur 500/650 oder 700/850, nur im Spiel umschalten, XMB bleibt auf Standard, webMAN-Einstellungen nicht ändern.
- **webMAN langsam abfragen:** immer nur eine Verbindung, Pausen dazwischen. Zu schnelles Abfragen hat Konsolen schon abstürzen lassen.
- **Nur offline spielen.** Im Spiel nie den Konsolenbefehl `set` benutzen.
- Keine fremden Dateien auf der Konsole ändern oder löschen, dev_blind bleibt aus.
- `zm_tall.elf`, `zm_talls.elf`, `zm_t20`, `zm_t20r`, `zm_t21`, `zm_t22` **nie laden**: Sie stürzen ab.
- Nichts zwischen dem Bildwechsel-Aufruf und dem Startzustand dahinter in die Befehlsliste des Grafikchips schreiben (Absturz am 31.12.).
- Teile nur bei ausgeschaltetem Schalter und nach einer Pause überschreiben.
- **Messen:** Bei 500 MHz verdeckt der Grafikchip jeden Gewinn am Prozessor. Prozessorteile deshalb mit `clip 1 8 8` messen. Immer mehrere Runden, Mittelwert statt bester Runde.
- **Nie ins Repo:** Spieldateien, PC-Pfade, Adressen, Schlüssel, Konsolenkennungen.
