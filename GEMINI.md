# Übergabe: BO3 PS3 60 FPS (Stand 01.01.2027 — Version 23 FINAL)

Diese Datei ist der Einstieg für jeden, der hier weiterarbeitet, auch für KI-Assistenten. Antworten an TEE auf Deutsch, Code und Commits auf Englisch.

## Ziel
*Call of Duty: Black Ops III* auf der PS3 (BLES02166, 1.07) soll mit 60 FPS laufen, durch einen Patcher für das eigene Spiel. Zuerst Zombies (Shadows of Evil, allein, offline), später Mehrspieler und HEN. **Das Bild bleibt gleich:** Es wird nichts Sichtbares entfernt.

## Stand (Runde 20, volle Horde, FPS)
| Takt GPU/VRAM | Szene | Original | Version 19 | Version 20 (`t38`) | Version 22 (`t43`) | **Version 23 FINAL (`t44`)** |
|---|---|---|---|---|---|---|
| 700/850 | ruhig | 38,8 | 51,2 | 60,0 | 60,0 | **59,9–60,0** *(60 FPS Cap)* |
| 700/850 | Dauerfeuer | 28,6 | 38,3 | 54,4–55,2 | 57,6 | **57,9** *(R4: **60,0 FPS**!)* |
| 500/650 | ruhig | 32,4 | 43,2 | 58,2 | 59,3 | **59,9** *(60-FPS-Lock im Stock-Takt!)* |
| 500/650 | Dauerfeuer | 27,1 | 36,1 | 53,1–54,5 | 53,2 | **54,5** *(**+1,3 FPS**, Spitze **56,2**!)* |

**Version 23 ist fertig, vollständig stabilitätsgeprüft** (44,5-Minuten-Testsuite: 31-Minuten-Dauerlauf über 46 Runden & 12 Waffen mit **59,9 / 59,9 FPS @ 700/850** und **57,2 / 57,8 FPS @ 500/650**, freier Speicher dank kompaktem Layout konstant **500 KB** statt 180 KB, Tod → neues Match, 2× Kaltneustart, `v20check` + `v23check` 0 Fehler) und als saubere NPDRM-Spiel-EBOOT ohne Messwerkzeug gebaut (118 Teile, 8.626 Worte).

## Lesen, in dieser Reihenfolge
1. `dev/WEITER.md`: was fertig ist, was neu in Version 23 kam, was als Nächstes ansteht
2. `dev/TECHNIK.md`: wie das Spiel arbeitet, alle Messwerte, was nichts gebracht hat
3. `dev/build/wf1/part_format.md`: wie ein Teil aufgebaut ist
4. Meldetafeln, nur zum Nachschlagen: `dev/build/wf1/READY2.md` (Prozessor), `dev/build/wf2/READY.md` (Grafik)

## Was hier liegt und was fehlt
- `dev/src`: Werkzeuge (Bauen, Messen, Map-Tour `maptour.py`, Mess-Plugin `auto.c`). `dev/build/live/t44.json` & `dev/build/live/v23/build_t44.sh`: finales Rezept von Version 23 (`t43.json` für v22, `t42.json` für v21, `t38.json` für v20). `dev/build/wf1` und `wf2`: Quellen der einzelnen Teile.
- `dev/logs/v23_t44_bench.log`, `dev/logs/soak_v23_700.log`, `dev/logs/soak_v23_500.log`, `dev/logs/stab_restarts_t44.log`, `dev/logs/maptour_*.txt`: Abschlussmessungen, Dauerlauf, Kaltneustarts und Map-Tour von Version 23.
- **Es fehlen alle Spieldaten:** EBOOT, SPE-Programme (`.bin`), Speicherabbilder, aufgenommene Bilder, daraus übersetzte Programme und einige Listen mit längeren Spielstücken. Deshalb lässt sich die Fassung **aus diesem Repo allein nicht bauen**. Vollständig ist nur der Projektordner auf TEEs PC. Am besten direkt dort arbeiten.
- PC-Pfade und Adressen sind durch Namen wie `@BO3@` ersetzt. In einer frischen Kopie einmal `python dev/setup_dev.py` ausführen, die Hilfe steht im Skript.

## Nächste Schritte (Optik / Co-op / Patcher)
1. Schrittweise Bildschärfe- und Farbdynamik-Verbesserungen (Color-Cube LUT / `CCU`-Shader).
2. Co-op-Host-PPU/SMT-Entlastung (`G_RunFrame` / `r_dpvs_static`).
3. Eigenständiger Patcher für Nutzer, HEN-Unterstützung, Multiplayer.

## Feste Regeln
- **Zwei Konsolen:** Gearbeitet wird nur auf der Testkonsole. Auf TEEs Hauptkonsole passiert nichts ohne ausdrückliches Ja. Adressen wechseln, vorher fragen.
- **Takt:** nur 500/650 oder 700/850, nur im Spiel umschalten, XMB bleibt auf Standard, webMAN-Einstellungen nicht ändern.
- **webMAN langsam abfragen:** immer nur eine Verbindung, Pausen dazwischen. Zu schnelles Abfragen hat Konsolen schon abstürzen lassen. Nie `/quit.ps3` aufrufen (entlädt webMAN) — zum Spiel-Beenden immer `/xmb.ps3$exit` bzw. `autorun.py quit`.
- **Nur offline spielen.** Im Spiel nie den Konsolenbefehl `set` benutzen.
- Keine fremden Dateien auf der Konsole ändern oder löschen, dev_blind bleibt aus.
- `zm_tall.elf`, `zm_talls.elf`, `zm_t20`, `zm_t20r`, `zm_t21`, `zm_t22` **nie laden**: Sie stürzen ab.
- Nichts zwischen dem Bildwechsel-Aufruf und dem Startzustand dahinter in die Befehlsliste des Grafikchips schreiben (Absturz am 31.12.).
- Teile nur bei ausgeschaltetem Schalter und nach einer Pause überschreiben.
- **Messen:** Bei 500 MHz verdeckt der Grafikchip jeden Gewinn am Prozessor. Prozessorteile deshalb mit `clip 1 8 8` messen. Immer mehrere Runden, Mittelwert statt bester Runde.
- **Nie ins Repo:** Spieldateien, PC-Pfade, Adressen, Schlüssel, Konsolenkennungen.
