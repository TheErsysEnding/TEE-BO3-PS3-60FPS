# Übergabe: BO3 PS3 60 FPS (Stand 31.12.2026)

Diese Datei ist der Einstieg für jeden, der hier weiterarbeitet, auch für KI-Assistenten. Antworten an TEE auf Deutsch, Code und Commits auf Englisch.

## Ziel
*Call of Duty: Black Ops III* auf der PS3 (BLES02166, 1.07) soll mit 60 FPS laufen, durch einen Patcher für das eigene Spiel. Zuerst Zombies (Shadows of Evil, allein, offline), später Mehrspieler und HEN. **Das Bild bleibt gleich:** Es wird nichts Sichtbares entfernt.

## Stand (Runde 20, volle Horde, FPS)
| Takt GPU/VRAM | Szene | Original | Version 19 | Version 20 FINAL (bo3zmt38s) |
|---|---|---|---|---|
| 700/850 | ruhig | 38,8 | 51,2 | **60,0** |
| 700/850 | Dauerfeuer | 28,6 | 38,3 | **55,2** *(Spitze 59,0)* |
| 500/650 | ruhig | 32,4 | 43,2 | **58,2** *(Spitze 60,2)* |
| 500/650 | Dauerfeuer | 27,1 | 36,1 | **54,5** *(Spitze 56,1)* |

**Version 20 ist fertig, vollständig stabilitätsgeprüft** (Tod & neues Match, zweite Karte Der Eisendrache mit 60,09 FPS @ 500/650, 2× Kaltneustart, 60-Minuten-Dauerlauf bei 700/850 und 500/650 ohne Speicherleck) und als saubere Spiel-EBOOT ohne Messwerkzeug gebaut (`PS3/Zombies 20 Zum Spielen/EBOOT.BIN`). Der Grafikfehler-Bug (`fpo` `.bss` in `fpow.c`/`fpov.c`) ist behoben.

## Lesen, in dieser Reihenfolge
1. `dev/WEITER.md`: was fertig ist, was repariert werden muss, was als Nächstes gemessen wird
2. `dev/TECHNIK.md`: wie das Spiel arbeitet, alle Messwerte, was nichts gebracht hat
3. `dev/build/wf1/part_format.md`: wie ein Teil aufgebaut ist
4. Meldetafeln, nur zum Nachschlagen: `dev/build/wf1/READY2.md` (Prozessor), `dev/build/wf2/READY.md` (Grafik)

## Was hier liegt und was fehlt
- `dev/src`: Werkzeuge (Bauen, Messen, Mess-Plugin `auto.c`). `dev/build/live/t38.json` & `dev/build/live/v20/build_t38.sh`: finales Rezept von Version 20. `dev/build/wf1` und `wf2`: Quellen der einzelnen Teile.
- `dev/logs/newbase_t38_bench.log`, `dev/logs/soak_v20_full.log`, `dev/logs/stab_restarts_t38.log`: Abschlussmessungen und 60-Minuten-Dauerlauf von Version 20.
- **Es fehlen alle Spieldaten:** EBOOT, SPE-Programme (`.bin`), Speicherabbilder, aufgenommene Bilder, daraus übersetzte Programme und einige Listen mit längeren Spielstücken. Deshalb lässt sich die Fassung **aus diesem Repo allein nicht bauen**. Vollständig ist nur der Projektordner auf TEEs PC. Am besten direkt dort arbeiten.
- PC-Pfade und Adressen sind durch Namen wie `@BO3@` ersetzt. In einer frischen Kopie einmal `python dev/setup_dev.py` ausführen, die Hilfe steht im Skript.

## Nächste Schritte (Version 21)
1. Flaschenhals-Analyse auf der Karte (RSX vs. PPU vs. SPEs vs. XDR-RAM) bei schweren Aussichten mit vielen Gebäuden und laufender Horde.
2. Eigene Dreieckslisten (`ilists` / `models/v2`) vom Kartenstart-Hänger befreien und zusammen mit `spe_draw/cache` einmessen.
3. Restliche Kandidaten aus `dev/logs/queue_0407_rest.txt` prüfen und gegenprüfen.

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
