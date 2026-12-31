# Übergabe: BO3 PS3 60 FPS (Stand 31.12.2026 — Version 21 FINAL)

Diese Datei ist der Einstieg für jeden, der hier weiterarbeitet, auch für KI-Assistenten. Antworten an TEE auf Deutsch, Code und Commits auf Englisch.

## Ziel
*Call of Duty: Black Ops III* auf der PS3 (BLES02166, 1.07) soll mit 60 FPS laufen, durch einen Patcher für das eigene Spiel. Zuerst Zombies (Shadows of Evil, allein, offline), später Mehrspieler und HEN. **Das Bild bleibt gleich:** Es wird nichts Sichtbares entfernt.

## Stand (Runde 20, volle Horde, FPS)
| Takt GPU/VRAM | Szene | Original | Version 19 | Version 20 (`t38`) | **Version 21 FINAL (`t42`)** |
|---|---|---|---|---|---|
| 700/850 | ruhig | 38,8 | 51,2 | 60,0 | **59,9** *(60 FPS Cap)* |
| 700/850 | Dauerfeuer | 28,6 | 38,3 | 54,4–55,2 | **56,4** *(Spitze 58,6)* |
| 500/650 | ruhig | 32,4 | 43,2 | 58,2 | **59,9** *(60 FPS Cap!)* |
| 500/650 | Dauerfeuer | 27,1 | 36,1 | 53,1–54,5 | **53,3** *(Dauerlauf 57,3 / 57,8)* |

**Version 21 ist fertig, vollständig stabilitätsgeprüft** (42-Minuten-Dauerlauf über 62 Runden & 12 Waffen mit **59,9 / 59,9 FPS @ 700/850** und **57,3 / 57,8 FPS @ 500/650**, freier Speicher konstant 180 KB, Tod → neues Match, 2× Kaltneustart, `v20check` 0 Fehler) und als saubere Spiel-EBOOT ohne Messwerkzeug gebaut (110 Teile, 7.974 Worte). Der Kartenstart-Hänger von `ilists` (33-Wort Flush-vor-Shaderpatch-Fix in SM/BSP/LIT) und die RSX-Selbstumschaltung (`late_end` am Einstieg von `0x3cdf9c` mit 4-Bilder-Entprellung) sind vollständig behoben.

## Lesen, in dieser Reihenfolge
1. `dev/WEITER.md`: was fertig ist, was neu in Version 21 kam, was als Nächstes ansteht
2. `dev/TECHNIK.md`: wie das Spiel arbeitet, alle Messwerte, was nichts gebracht hat
3. `dev/build/wf1/part_format.md`: wie ein Teil aufgebaut ist
4. Meldetafeln, nur zum Nachschlagen: `dev/build/wf1/READY2.md` (Prozessor), `dev/build/wf2/READY.md` (Grafik)

## Was hier liegt und was fehlt
- `dev/src`: Werkzeuge (Bauen, Messen, Mess-Plugin `auto.c`). `dev/build/live/t42.json` & `dev/build/live/v21/build_t42.sh`: finales Rezept von Version 21 (`t38.json` / `v20/build_t38.sh` für Version 20). `dev/build/wf1` und `wf2`: Quellen der einzelnen Teile.
- `dev/logs/v21_t42_bench.log`, `dev/logs/soak_v21_700.log`, `dev/logs/soak_v21_500.log`, `dev/logs/stab_restarts_t42.log`: Abschlussmessungen, 42-Minuten-Dauerlauf und Kaltneustarts von Version 21.
- **Es fehlen alle Spieldaten:** EBOOT, SPE-Programme (`.bin`), Speicherabbilder, aufgenommene Bilder, daraus übersetzte Programme und einige Listen mit längeren Spielstücken. Deshalb lässt sich die Fassung **aus diesem Repo allein nicht bauen**. Vollständig ist nur der Projektordner auf TEEs PC. Am besten direkt dort arbeiten.
- PC-Pfade und Adressen sind durch Namen wie `@BO3@` ersetzt. In einer frischen Kopie einmal `python dev/setup_dev.py` ausführen, die Hilfe steht im Skript.

## Nächste Schritte (Version 22 / Zukunft)
1. Weitere SPE-Optimierungen (`r_add_staticmodel`/`sun`, `fx_add_mark`/`fx_draw` Zeilencaches, `nuge_physics_collision`).
2. Splitscreen & weitere DLC-Karten testen.
3. Eigenständiger Patcher für Nutzer, HEN-Unterstützung, Multiplayer.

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
