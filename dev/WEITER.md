# Hier geht es weiter (Stand 2026-12-31, 15:05 — Version 20 FINAL abgeschlossen!)
Alle Messreihen und Stabilitätstests für **Version 20** sind abgeschlossen. Einzelheiten jedes Teils: `build/wf2/READY.md` (Grafik), `build/wf1/READY2.md` (Prozessor), `TECHNIK.md`.

## Version 20 FINAL (fertig gebaut & vollständig verifiziert)
- **Spiel-EBOOT (ohne Messwerkzeug):** `PS3/Zombies 20 Zum Spielen/EBOOT.BIN` (`7.193.248` Bytes, SHA-256 `f4743b39cb30c8b9b8071206f0b6272ef00b493603652a690a483486c341a746`), gebaut mit `src/play.sh` aus `build/patch/zm_t38s.elf` (`all7`-Aufbau, exakt der getestete Code). `signcheck.py` (alle 8 Segmente `True`) & RPCS3-Starttest bestanden.
- **Mess-EBOOT (mit Messwerkzeug):** `PS3/Zombies 20 Gesamt E/EBOOT.BIN` (`bo3zmt38s`, 101 Teile, 6831 Worte, 48 KB Code frei, Rezept `build/live/t38.json`, ELF `build/patch/zm_t38s.elf`).
- **Wichtige Reparaturen gegenüber Gesamt D (`bo3zmt36s`):**
  - **Grafikfehler-Fix (`fpo` `.bss`-Bug, betrifft auch Version 19):** In `src/spe/fpow.c` und `src/spe/fpov.c` lag `static u32 ready;` in `.bss` (`0x23300`) außerhalb von `fpo.bin`, während `PAT[256]` (`0x2a7c0`) von anderen SPE-Aufträgen überschrieben wurde. Durch `static u32 ready __attribute__((section(".data"))) = 1;` liegt `ready` jetzt in `fpo.bin` (`0x23020`) — 0 Flimmern, 0 helle Zombies, 0 Black-/Greenscreens. `build/patch/zm_all10.elf` wurde damit neu gebaut (Sicherung: `zm_all10_pre_fpofix.elf`).
  - **Reparierte Teile eingebaut:** `attack_lamp` (`lamps`: Wort 0 = 0 = „an“, ohne `final`), `post/nd/final` (`ndz`: Listen 3, 4, 5, 10, 11, 12 mit abgefragt), `cache2` ohne die 3 `attack_cache`-Worte, `spefx`, `phys`, `drawcache`, `fxl`. `src/ldfile.py`: `give` auf `0x2c9f900` verschoben.
- **Standard-Benchmark `crowdbase.py 4` auf `.101` (`logs/newbase_t38_bench.log`, Runde 20, volle Horde):**
  - **500/650 (Stock):** ruhig **58,2 FPS** (`17,2 ms`, Spitze `60,2`), Dauerfeuer **54,5 FPS** (`18,3 ms`, Spitze `56,1`) — vs. Gesamt D (`55,9 / 48,7`), Version 19 (`43,2 / 36,1`), Original (`32,4 / 27,1`).
  - **700/850:** ruhig **60,0 FPS** (`16,7 ms`), Dauerfeuer **55,2 FPS** (`18,1 ms`, Spitze `59,0`).
- **Vollständige Stabilitätstests auf `.101` (`bo3zmt38s`) — alle bestanden:**
  - Live-Sichtprüfung durch TEE: 0 Flimmern, deutlich flüssiger beim Durchschießen.
  - Tod & Game Over → Lobby → Neues Match: bestanden.
  - Zweite Karte (`Der Eisendrache`, Stock 500/650): **60,09 FPS** (181 Bilder in 3012 ms), `v20check` 0 Fehler.
  - 2× Kaltneustart (`logs/stab_restarts_t38.log`): bestanden, `v20check` 0 Fehler.
  - **60-Minuten-Dauerlauf (`logs/soak_v20_full.log`, 61,4 min gesamt):**
    - 30,7 min @ 700/850 (46 Runden): Feuer+Laufen **60,0 FPS**, Schauen **59,9 FPS**, freier Speicher durchgehend **180 KB**.
    - 30,7 min @ 500/650 (46 Runden): Feuer+Laufen **55,5 FPS**, Schauen **56,4 FPS**, freier Speicher durchgehend **180 KB**.
    - Abschließender `v20check.py` nach 61,4 min (`leveltime 3687900 ms`): `Eckpunktprogramme [127, 153, 42, 4] richtig`, `unbekannte Figurenprogramme 0 | Grenze richtig`. Screenshots (`logs/shots/soak_v20_*.png`) sauber.

## Offen für Version 21
- **Eigene Dreieckslisten (`ilists` / `models/v2/part/final3`):** Durch Bisektion als alleinige Ursache für einen Kartenstart-Hänger isoliert (RSX hing bei `get=0x3859ebe0` an ungepatchtem `r_shaderpatch_ps3`-Selbstsprung `2859ebe0` bei 0 laufenden SPE-Jobs). Die drei Reparaturen (`filt.c`, `lit.c`, `late.S`/`late.c`) sind bereits im Quellcode, müssen aber für Version 21 auf den Kartenstart-Hänger untersucht und sauber mit `spe_draw/cache` zusammen gemessen werden.
- **Restliche noch nicht gemessene Punkte aus `logs/queue_0407_rest.txt`:** `earlybench`/`boundsbench` (freien Chipspeicher statt `cdf7a000` wählen), `map + pbox`, `near`, `spe_ents`, `take/kn` (`d5d000` laut `READY2.md`). Verlierer bereits aussortiert (`rep`, `glow`, `down`, `spe_ents` alt, `kern`, `rays`, `shcopy`, `np2`).

## Konsolenstand (Stand 2026-12-31, 15:05)
- `.101` (Testkonsole): sauber im XMB, 500/650 MHz. Zuletzt getestete EBOOT noch auf HDD (`bo3zmt38s` = `Zombies 20 Gesamt E`); `Zombies 20 Zum Spielen` kann bei Bedarf hochgeladen werden.
- `.107` (TEEs Hauptkonsole): unberührt. `logs/user107_tee107_0408.txt` wurde ausgewertet (Grafikfehler stammten vom selben `fpo`-`.bss`-Bug, jetzt behoben).
- Sicherung: bei Bedarf neu anlegen mit `python src/sichern.py 2026-12-31_v20`.
