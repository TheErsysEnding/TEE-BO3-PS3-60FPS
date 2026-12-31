# Hier geht es weiter (Stand 2026-12-31, 19:30 — Version 21 FINAL abgeschlossen!)
Alle Messreihen und Stabilitätstests für **Version 21** sind abgeschlossen. Einzelheiten jedes Teils: `build/wf2/READY.md` (Grafik), `build/wf1/READY2.md` (Prozessor), `TECHNIK.md`.

## Version 21 FINAL (fertig gebaut & vollständig verifiziert)
- **Spiel-EBOOT (ohne Messwerkzeug):** `PS3/Zombies 21 Zum Spielen/EBOOT.BIN` (`7.220.224` Bytes, SHA-256 `98e12dcd7aa4f6074c30e0391184b01993917ef2c3ca69424879b88be8399744`), gebaut mit `src/play.sh` aus `build/patch/zm_t42s.elf` (`all7`-Aufbau, exakt der getestete Code, 110 Teile, 7.974 geänderte Worte, 13 KB frei im Endlayout `hi=d5ee80`). `signcheck.py` (alle 8 Segmente `True`), 0 `tee_bo3`-Referenzen & RPCS3-Starttest bestanden.
- **Rezept & Build:** `build/live/t42.json`, `build/live/v21/build_t42.sh`, `build/live/v21/part_v21.json`, `build/live/v21/pdat.S`.
- **Was gegenüber Version 20 neu eingebaut & repariert wurde:**
  1. **Eigene Dreieckslisten (`ilists` / `models/v2/part/final3`) — Kartenstart-Hänger dauerhaft behoben + RSX-Selbstumschaltung repariert:**
     - **Ursache des Kartenstart-Hängers gefunden & behoben (33 SPU-Worte, 0 Extra-Bytes):** In den drei Original-SPE-Programmen `r_draw_lit_static_model` (`0xbbec8c..0xbbecb4`), `r_draw_lit_bsp` (`0xbab114..0xbab13c`) und `r_draw_lit` (`0xb91c4c..0xb91c74`) wurde `r_shaderpatch_ps3` *vor* `flush()` gestartet. Beim Kartenstart (alle anderen SPEs frei) überschrieb `flush()` danach den bereits gepatchten Shader wieder mit dem alten Selbstsprung (`2819cbe0`). Alle drei Stellen rufen jetzt zuerst `end()` + `flush()` und erst danach `r_shaderpatch_ps3` auf (`mkpart3.py`).
     - **RSX-Selbstumschaltung (`late.S` / `late.c`):** `late_end` auf den Einstieg von `0x3cdf9c` (unmittelbar *vor* dem VSync-/Leerlauf-Warten, statt danach bei `0x3c640c`) gelegt und 4-Bilder-Einschaltentprellung (`late_set = { 4400, 3950, 4, 4 }`) ergänzt (`t_late.py`: `cases 6096 wrong 0`). Dadurch schaltet `ilists` bei GPU-Engpass (500/650 ruhig & gebäudelastige Aussichten) automatisch EIN und bei ausreichend GPU-Luft (700/850 und CPU-begrenztes Dauerfeuer) automatisch AUS (kein SPE-Nachteil).
  2. **Geprüfte Prozessor-/SPE-/Grafik-Gewinner aus Runde 2 integriert:**
     - `rays` (`rmap` + `rpbox`, geprüft `RIGHT` durch `attack_r2_main` / `attack_fig`): schnellere Strahlentests auf dem Hauptthread.
     - `shcopy` (`spe_draw/shpatch/part.json`, 65 Worte in `r_shaderpatch_ps3`, geprüft `RIGHT` durch `attack_cache`): 128-Byte-Kopierschleife mit Branch-Hint.
     - `bspadd` + `bspsun` (`spe_ents/live2` + `live3`, 471 + 412 Worte in place): `r_add_bsp` + `r_add_bsp_sun` von `1,976` auf `0,843 ms` SPE-Zeit gekürzt.
     - `near` (`wf2/sim/near/part.json`, `NEARW = 2`): Figuren nach Distanz nah-zu-fern sortiert für besseren ZCULL.
     - `np2` + `pdat` (`r2_main/p3`, geprüft `RIGHT` durch `attack_r2_main`): Netzwerkstatus alle 500 ms statt 100 ms; nicht angeschlossene Controller-Slots nicht mehr abgefragt.
  3. **Live geprüft & bewusst NICHT eingebaut:** `r2_server` `pm_take` (`17,6 ms`) / `pm_kn` (`17,5 ms`) lagen innerhalb der Messstreuung von `base` (`17,7 ms`) und hatten noch kein `attack_cache`-Urteil.
- **Standard-Benchmark `crowdbase.py 4` auf `.101` (`logs/v21_t42_bench.log`, Runde 20, volle Horde, Out-of-the-Box):**
  - **500/650 (Stock):** ruhig **59,9 FPS** (`16,7 ms`, gelockte 60 FPS! vs. v20 `58,2 FPS`), Dauerfeuer **53,3 FPS** (`18,8 ms`, Spitze `54,4`).
  - **700/850 (OC):** ruhig **59,9 FPS** (`16,7 ms`), Dauerfeuer **56,4 FPS** (`17,7 ms`, Spitze **58,6 FPS**! vs. v20 `54,4 / 55,2 FPS` — **+2,0 FPS** im Dauerfeuer!).
- **Vollständige Stabilitätstests auf `.101` (`bo3zmt42s`) — alle bestanden:**
  - **42-Minuten-Dauerlauf (`logs/soak_v21_700.log` + `logs/soak_v21_500.log`, 62 Runden, alle 12 Waffen, Granaten, Pause & Bewegung):**
    - 20,8 min @ 700/850 (31 Runden): Feuer+Laufen **59,9 FPS**, Umsehen **59,9 FPS**, freier Speicher durchgehend **180 KB**.
    - 20,8 min @ 500/650 Stock (31 Runden): Feuer+Laufen **57,3 FPS**, Umsehen **57,8 FPS** (vs. v20 `55,5 / 56,4 FPS`, **+1,8 / +1,4 FPS** im echten Spielbetrieb!), freier Speicher durchgehend **180 KB**.
    - Post-Soak `v20check` nach 51 min Spielzeit: `Eckpunktprogramme [127, 153, 42, 4] richtig`, `unbekannte Figurenprogramme 0 | Grenze richtig`. Screenshots (`v21_*`, `soak_v21_*`) sauber, 0 Grafikfehler.
  - **Tod → Game Over → Lobby → Neues Match + 2× Kaltneustart (`logs/stab_restarts_t42.log`):** alle bestanden, 0 Hänger, `v20check` nach jedem Kaltneustart 0 Fehler.

## Hardware-Flaschenhals-Analyse (Stand Version 20/21, `logs/map_bottleneck_v20.json`)
- **Weite Gebäude-Aussichten bei 500/650 (z. B. Junction `junc_e`):** 99,8 % RSX-begrenzt (Geometrie/Dreiecksanzahl, *nicht* XDR-Vertex-Lesen — `vpcost.txt` zeigte nur `0,015 ms` XDR-Kosten), weshalb `ilists` den direkten RSX-Gewinn liefert.
- **Dauerfeuer bei 700/850:** PPU-2-Way-SMT ausgelastet (~70 % der Frame-Zeit 2–4 Threads aktiv) und ~27–29 % XDR-RAM-L2-Cache-Miss-Stalls auf `main` & `server`.

## Offen für Version 22 / Zukunft
- Weitere SPE-Arbeit (`r_add_staticmodel`/`sun`, `fx_add_mark`/`fx_draw` Zeilencaches, `nuge_physics_collision`)
- Messungen im Splitscreen und auf weiteren DLC-Karten
- Eigenständiger Patcher für Nutzer (ohne Spieldateien), HEN-Unterstützung, Multiplayer

## Konsolenstand (Stand 2026-12-31, 19:30)
- `.101` (Testkonsole): sauber im XMB, 500/650 MHz.
- `.107` (TEEs Hauptkonsole): unberührt.
