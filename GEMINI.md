# Übergabe: BO3 PS3 60 FPS (Stand 01.01.2027 — Version 24 FINAL)

Diese Datei ist der Einstieg für jeden, der hier weiterarbeitet, auch für KI-Assistenten. Antworten an TEE auf Deutsch, Code und Commits auf Englisch.

> **Hinweis (Urlaubspause):** Bis Ende Januar (ca. 2–4 Wochen) kommen voraussichtlich keine neuen Updates. **PS3HEN (4.90 CEX PS3HEN 3.2.2) und CFW (CEX/DEX/PEX) werden ab Version 24 beide mit derselben NPDRM-EBOOT/PKG unterstützt und sind live verifiziert!**

## Ziel
*Call of Duty: Black Ops III* auf der PS3 (BLES02166, 1.07) soll mit 60 FPS laufen, durch einen Patcher für das eigene Spiel. Zuerst Zombies (Shadows of Evil, allein, offline), später Mehrspieler und HEN. **Das Bild bleibt gleich:** Es wird nichts Sichtbares entfernt.

## Stand (Runde 20, volle Horde, FPS)
| Takt GPU/VRAM | Szene | Original | Version 19 | Version 20 (`t38`) | Version 23 (`t44`) | **Version 24 FINAL (`t45`)** |
|---|---|---|---|---|---|---|
| 700/850 | ruhig | 38,8 | 51,2 | 60,0 | 59,9–60,0 | **59,9–60,0** *(60 FPS Cap)* |
| 700/850 | Dauerfeuer | 28,6 | 38,3 | 54,4–55,2 | 57,9 | **58,5** *(R3: **59,8 FPS**; Unsterbliche Horde **57,6** vs. v23 56,1!)* |
| 500/650 | ruhig | 32,4 | 43,2 | 58,2 | 59,9 | **59,9–60,0** *(60-FPS-Lock im Stock-Takt!)* |
| 500/650 | Dauerfeuer | 27,1 | 36,1 | 53,1–54,5 | 54,5 | **54,6** *(Spitze **56,5**; Unsterbliche Horde **53,9**)* |

| 500/650 (HEN 3.2.2) | ruhig / Unsterbl. Horde | 32,4 / — | — | — | — | **59,8 / 53,6** *(identisch zu DEX/CFW `53,9`!)* |

**Version 24 ist fertig, vollständig stabilitätsgeprüft** (43,7-Minuten-Testsuite: 31-Minuten-Dauerlauf über 46 Runden & 12 Waffen mit **60,0 / 59,9 FPS @ 700/850** und **56,6 / 57,5 FPS @ 500/650**, freier Speicher durchgehend konstant **500 KB**, Tod → neues Match, 2× Kaltneustart, `v20check` + `v24check` 0 Fehler) und als saubere **NPDRM-Spiel-EBOOT + GameData-PKG** (119 Teile, 8.653 Worte) gebaut, die live auf **CFW (CEX/DEX/PEX) und PS3HEN 4.90 CEX 3.2.2** (inkl. Online-Zombies) verifiziert ist.

## Lesen, in dieser Reihenfolge
1. `dev/WEITER.md`: was fertig ist, was neu in Version 24 kam, was als Nächstes ansteht
2. `dev/TECHNIK.md`: wie das Spiel arbeitet, alle Messwerte, was nichts gebracht hat
3. `dev/build/wf1/part_format.md`: wie ein Teil aufgebaut ist
4. Meldetafeln, nur zum Nachschlagen: `dev/build/wf1/READY2.md` (Prozessor), `dev/build/wf2/READY.md` (Grafik)

## Was hier liegt und was fehlt
- `dev/src`: Werkzeuge (Bauen, Messen, `crowdbase_hard.py`, Map-Tour `maptour.py`, Mess-Plugin `auto.c`). `dev/build/live/t45.json` & `dev/build/live/v24/build_t45.sh`: finales Rezept von Version 24 (`t44.json` für v23, `t43.json` für v22, `t42.json` für v21, `t38.json` für v20). `dev/build/wf1` und `wf2`: Quellen der einzelnen Teile.
- `dev/logs/v24_probe.log`, `dev/logs/v24_pm_kernel_ab.log`, `dev/logs/v24_t45_bench.log`, `dev/logs/v24_hen_soe_bench.log`, `dev/logs/soak_v24_700.log`, `dev/logs/soak_v24_500.log`, `dev/logs/stab_restarts_t45.log`: Abschlussmessungen, Hard-Fire-Analysen, PS3HEN-1:1-Benchmark, Dauerlauf und Kaltneustarts von Version 24.
- **Es fehlen alle Spieldaten:** EBOOT, PKG, SPE-Programme (`.bin`), Speicherabbilder, aufgenommene Bilder, daraus übersetzte Programme und einige Listen mit längeren Spielstücken. Deshalb lässt sich die Fassung **aus diesem Repo allein nicht bauen**. Vollständig ist nur der Projektordner auf TEEs PC. Am besten direkt dort arbeiten.
- PC-Pfade und Adressen sind durch Namen wie `@BO3@` ersetzt. In einer frischen Kopie einmal `python dev/setup_dev.py` ausführen, die Hilfe steht im Skript.

## Nächste Schritte (nach der Urlaubspause ab Ende Januar)
1. Eigenständiger Delta-Patcher für Nutzer (sicherer öffentlicher GitHub-Release).
2. RSX-Optimierung für 500/650 Stock & HEN (u. a. The Giant Hof `LIT 6,06 ms` / `TRANS 2,54 ms`, Depth-Bounds-Test, Sprite-Meshes).
3. Schrittweise Bildschärfe- und Farbdynamik-Verbesserungen (Color-Cube LUT / `CCU`-Shader) & Co-op-Host-Entlastung.
4. Multiplayer.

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
- **Nie ins Repo:** Spieldateien, `.pkg`, EBOOTs, PC-Pfade, Adressen, Schlüssel, Konsolenkennungen.
