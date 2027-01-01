# Hier geht es weiter (Stand 2027-01-01, 02:35 — Version 22 FINAL abgeschlossen!)
Alle Messreihen und Stabilitätstests für **Version 22** sind abgeschlossen. Einzelheiten jedes Teils: `build/wf2/READY.md` (Grafik), `build/wf1/READY2.md` (Prozessor), `TECHNIK.md`.

## Version 22 FINAL (fertig gebaut & vollständig verifiziert)
- **Spiel-EBOOT (ohne Messwerkzeug):** `PS3/Zombies 22 Zum Spielen/EBOOT.BIN` (`7.223.872` Bytes, SHA-256 `131e391f7de4b2cb7b13c7a83348eca3753f59809565f33210c5129a639d6b0d`), gebaut mit `src/play.sh` aus `build/patch/zm_t43s.elf` (`all7`-Aufbau, exakt der getestete Code, **114 Teile**, **8.615 geänderte Worte**, 5 KB frei im Endlayout `hi=d5ee80`). `signcheck.py` (alle 8 Segmente `True`), 0 `tee_bo3`-Referenzen & RPCS3-Starttest bestanden.
- **Rezept & Build:** `build/live/t43.json`, `build/live/v22/build_t43.sh`, `build/live/v22/rec22all.sh`, `build/live/v22/part_{jobadd4,coll,fxspu,link}.json`.
- **Was gegenüber Version 21 neu eingebaut wurde (100 % CPU/SPE + Server-Entlastung, ohne Bildänderung):**
  1. **`jobadd4` (`order + store + overlap`, ersetzt `leaf_sys_jobadd`):** Live auf `.101` über 312.131 Jobs als schnellste von 7 Formen gemessen (`1,450 -> 1,346 µs` je Job, lange Hänger `>50 µs` um **-40 %** gesenkt `809 -> 485`, `-0,11 ms` Hauptthread).
  2. **`pose2 + ik` (`attack_r2_server/part.json`, ersetzt `attack_fire_pose`):** 16×4-Set-Associative-Knochentabelle bis 128 Knochen + schneller Read-Only-IK-Check (`10,4 Mio.` Thread-Verschränkungen 0 Fehler; entlastet Server `-0,70 ms`, Main `-0,25 ms`, Helper `-0,26 ms` und reduziert SMT-Last während `G_RunFrame`).
  3. **`srvlink` (`r2_server/final/link.S`, 1 Stelle `5eec80`):** Schneller Welt-Relink auf dem Server-Thread (`-0,24 ms` je Server-Frame).
  4. **`collnew` (`nuge_physics_collision`, 176 SPU-Worte in place bei `0xc59f80`, 0 Extra-Bytes):** Atomics um **-68 %** reduziert (`2.708 -> 864`), SPE-Zeit `2,701 -> 2,189 ms` (`-0,51 ms`), **87/87** Multi-SPE-Kanonik-Prüfungen (`canon.sh`) bestanden.
  5. **`fxspu` (SPE-Zeilencaches mit `linecache.py` für `fx_add_mark`, `fx_draw`, `fx_elemsetup`):**
     - `fx_add_mark`: `1,216 -> 0,566 ms` (**-0,65 ms**, DMA-Gets `3.877 -> 896` = **-77 %**), 0 Schreib-Überlappungen mit `fx_draw`/`fx_elemsetup`.
     - `fx_draw` (`0,876 -> 0,804 ms`, ohne kollidierenden Branch-Hint `ce8970` von `fxl`) + `fx_elemsetup` (`1,363 -> 1,296 ms`).
     - Alle 3 Programme bit-exakt bewiesen (`0` verschiedene Bytes in `fire` & `r20c`, inkl. `keepls=1, junk=1`).
  6. **Feinabstimmung `late_set` (`{4150, 3750, 3, 4}`)** in `models/v2/late/late.S` (`t_late.py`: `cases 6096 wrong 0`).
  7. **Live gemessen & bewusst NICHT eingebaut:** `r2_waitdraw/early` (`-0,01 ms` Feuer / `-0,02 ms` ruhig — kein realer Gewinn auf Top von `r_sceneents_model`).
- **Standard-Benchmark `crowdbase.py 4` auf `.101` (`logs/v22_t43_bench.log`, Runde 20, volle Horde, Out-of-the-Box):**
  - **700/850 (OC):** ruhig **60,0 FPS** (`16,7 ms`), Minigun-Dauerfeuer **57,6 FPS** (`17,3 ms`, **Spitze 59,1 FPS**, kein einziger Durchgang unter 56,9 FPS! — **+1,2 FPS** über v21, **+3,2 FPS** über v20!).
  - **500/650 (Stock):** ruhig **59,3 FPS** (`16,9 ms`, Runden 2–4 gelockt **59,8–59,9 FPS**), Minigun-Dauerfeuer **53,2 FPS** (`18,8 ms`, Spitze **54,8 FPS**).
- **Vollständige Stabilitätstests auf `.101` (`bo3zmt43s`) — alle bestanden (`ALL_V22_STABILITY_OK`):**
  - **31-Minuten-Dauerlauf (`logs/soak_v22_700.log` + `logs/soak_v22_500.log`, 46 Runden, alle 12 Waffen, Granaten, Nachladen, Pause & Bewegung):**
    - 15,4 min @ 700/850 (23 Runden): Feuer+Laufen **59,9 FPS**, Umsehen **59,9 FPS**, freier Speicher durchgehend **180 KB**.
    - 15,4 min @ 500/650 Stock (23 Runden): Feuer+Laufen **57,2 FPS**, Umsehen **57,9 FPS**, freier Speicher durchgehend **180 KB**.
    - Post-Soak `v20check`: `Eckpunktprogramme [127, 153, 42, 4] richtig`, `unbekannte Figurenprogramme 0 | Grenze richtig`. Screenshots (`v22_*`) sauber, 0 Grafikfehler.
  - **Tod → Game Over → Lobby → Neues Match + 2× Kaltneustart (`logs/stab_restarts_t43.log`):** alle bestanden, 0 Hänger, `v20check` nach jedem Kaltneustart 0 Fehler.

## Nächste Schritte (Map-Tour + Optik / Version 23)
1. **Zero-Overhead Map-Tour-Tool (Ringpuffer + Heatmap / Live-Spot-Recorder)** für eine komplette Runde über alle Bezirke (Junction, Footlight, Canals, Waterfront, Rift) mit regulär geöffneten Türen.
2. **Gezielte Map-RSX-Optimierung + optionale Bildschärfe-/Farbdynamik-Verbesserungen** Schritt für Schritt, wo genug FPS-Polster vorhanden ist.
3. Eigenständiger Nutzer-Patcher, HEN-Unterstützung, Multiplayer.

## Konsolenstand (Stand 2027-01-01, 02:35)
- `.101` (Testkonsole): sauber im XMB, 500/650 MHz.
- `.107` (TEEs Hauptkonsole): `Zombies 21 Zum Spielen/EBOOT.BIN` auf TEEs Wunsch hochgeladen & verifiziert (`MATCH: True`).
