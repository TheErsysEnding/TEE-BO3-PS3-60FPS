# Hier geht es weiter (Stand 2027-01-01, 08:15 — Version 23 FINAL abgeschlossen!)
Alle Messreihen und Stabilitätstests für **Version 23** sind abgeschlossen. Einzelheiten jedes Teils: `build/wf2/READY.md` (Grafik), `build/wf1/READY2.md` (Prozessor), `TECHNIK.md`.

## Version 23 FINAL (fertig gebaut & vollständig verifiziert)
- **Spiel-EBOOT (ohne Messwerkzeug, NPDRM `type=0x8`):** `PS3/Zombies 23 Zum Spielen/EBOOT.BIN` (`7.231.104` Bytes, SHA-256 `deab64bb7d0be58e6f98421b2a2ae1201447578f4d000195778af40ecc2d94d0`), gebaut mit dem aktualisierten `src/play.sh` aus `build/patch/zm_t44.elf` (`hi=d77300` kompaktes RAM-Layout, **+320 KB mehr freier Spielspeicher** im Betrieb, **118 Teile**, **8.626 geänderte Worte**, `0x7c80b0` übersprungen, `make_self_npdrm` mit `EP0002-BLES02166_00-BLACKOPS3TU50000`). `signcheck.py` (alle 8 Segmente `True`), 0 `tee_bo3`-Referenzen & RPCS3-Starttest bestanden.
- **Mess-EBOOT (NPDRM `type=0x8`, gefixter Controller):** `PS3/Zombies 23 NPDRM Mess-EBOOT/EBOOT.BIN` (`7.233.760` Bytes, SHA-256 `9b03945021ad141e7145e44fef418344a5d0b931c894cafac87d25ab4ab6288e`, 8/8 `signcheck` `True`).
- **Rezept & Build:** `build/live/t44.json`, `build/live/v23/build_t44.sh`, `build/live/v23/part_anw.json`, `build/live/v23/v23check.py`, `src/maptour.py`.
- **Was gegenüber Version 22 neu eingebaut wurde (4 unabhängig geprüfte RSX- + Main-Thread-Teile + kompaktes RAM-Layout + Controller- & NPDRM-Fix):**
  1. **`rep` (`attack_rep/final/part.json`, RSX GPU, 0 B Arbeitsspeicher):** Verlegt bis zu 1.790 Occlusion-Reports/Frame in den RSX-VRAM (`feed0000`, `0,41 -> 0,13 µs` pro Report, `-0,3 bis -0,5 ms` RSX pro Frame; über 9.366 Fence-Positionen geprüft).
  2. **`glow1` (`attack_rep/glow1/final/part.json`, RSX GPU, 128 B):** 8-Bit-Glow-Read `u = sqrt(1 - 2^(-1,3*glow))` (1 Zyklus statt 4 Zyklen Half-Float im Color-Correction-Pass; live über 121.213 Frames aktiv, 0 unbekannte Shader, 0 sichtbare Unterschiede).
  3. **`down` (`post/down/part.json`, RSX GPU, 64 B):** Legt die ersten beiden Post-Processing-Downsample-Pässe (`960x720 -> 320x360 -> 320x180`) in einen Pass zusammen (live `121.691 / 121.691` Frames = 100,0 % aktiv, 0 Fallbacks).
  4. **`anw` (`build/live/v23/part_anw.json` aus `wf1/r2_main/p4/`, PPU Main Thread, 1 KB):** Zieht `anim_all` (`16b87c`) in freie Physik-Wartezeiten (`1f37c`, `20b28`) vor (`-0,4 bis -0,5 ms` Main Thread; live über 10,17 Mio. vorgezogene Entitäten und 382.314 verzögerte Notifies fehlerfrei).
  5. **Kompaktes Layout (`hi=d77300`) + `pdat.S`-Controller-Fix (`r4 - 112`) + NPDRM-Signierung (`src/play.sh`):** Freier Spielspeicher im Betrieb steigt von **180 KB → 500 KB (+320 KB!)**; echter PS3-Controller funktioniert auch in Mess-EBOOTs; NPDRM `type=0x8` kompatibel.
  6. **Verworfen nach PC-Simulation:** Generischer `linecache` für `model_skel`, `dobj_skin`, `dobj_skel`, `r_add_staticmodel_sun` (streamen einmalige Pro-Entität-Puffer -> langsamer bzw. Diffs).
- **Standard-Benchmark `crowdbase.py 4` auf `.101` (`logs/v23_t44_bench.log`, Runde 20, volle Horde):**
  - **500/650 (Stock):** ruhig **59,9 FPS** (`16,7 ms`, **+0,6 FPS** ggü. v22 -> praktisch 60-FPS-Lock im Stock-Takt!), Minigun-Dauerfeuer **54,5 FPS** (`18,3 ms`, **+1,3 FPS / -0,5 ms** ggü. v22, Spitze **56,2 FPS**!).
  - **700/850 (OC):** ruhig **59,9 FPS** (`16,7 ms`), Minigun-Dauerfeuer **57,9 FPS** (`17,3 ms`, **+0,3 FPS** ggü. v22, Runde 4 erreichte volle **60,0 FPS** unter Dauerfeuer!).
- **Vollständige Stabilitätstests auf `.101` (`bo3zmt44s`) — alle bestanden (`ALL_V23_STABILITY_OK`, 44 min 28 s Laufzeit):**
  - **31-Minuten-Dauerlauf (`logs/soak_v23_700.log` + `logs/soak_v23_500.log`, 46 Runden, alle 12 Waffen, Granaten, Nachladen, Pause & Bewegung):**
    - 15,4 min @ 700/850 (23 Runden): Feuer+Laufen **59,9 FPS**, Umsehen **59,9 FPS**, freier Speicher durchgehend **500 KB**!
    - 15,4 min @ 500/650 Stock (23 Runden): Feuer+Laufen **57,2 FPS**, Umsehen **57,8 FPS**, freier Speicher durchgehend **500 KB**!
    - Post-Soak `v20check` + `v23check`: `Eckpunktprogramme [127, 153, 42, 4] richtig`, `unbekannte Figurenprogramme 0 | Grenze richtig`, `anw: 10,17 Mio. Entitäten`, `glow1: 121.213 Frames`, `down: 121.691/121.691 Frames (0 Fallbacks)`. Screenshots (`v23_*`, `soak_v23_*`) alle sauber, 0 Grafikfehler.
  - **Tod → Game Over → Lobby → Neues Match + 2× Kaltneustart (`logs/stab_restarts_t44.log`):** alle bestanden, 0 Hänger, `v20check` + `v23check` nach jedem Kaltneustart 0 Fehler.

## Nächste Schritte (Optik / Schärfe & Farbe / Co-op / Patcher)
1. **Schrittweise Optik-Verbesserung (Schärfe & Farbdynamik):** Über die 32×32×32 3D-Color-Cube-LUT (`0x2e50000`) / den eigenen `CCU`-Post-Shader (`glow.S`) lassen sich Kontrast/Sättigung mit **0,00 ms GPU-Aufpreis** sowie dezente Nachschärfung testen, wo im 700/850-Betrieb genug RSX-Reserve besteht.
2. **Co-op-Host-PPU/SMT-Optimierung:** TEEs 18:45-Min-Online-Co-op-Host-Log (`59,44 FPS` Schnitt, min `53,66 FPS`) zeigte als einzige Drops PPU-Main+Server-Spitzen (`G_RunFrame` + `SV_SendClientMessages` + `r_dpvs_static`).
3. Eigenständiger Nutzer-Patcher, HEN-Unterstützung, Multiplayer.

## Konsolenstand (Stand 2027-01-01, 08:15)
- `.101` (Testkonsole): sauber im XMB, 500/650 MHz (`bo3zmt44s` installiert).
- `.107` (TEEs Hauptkonsole): unberührt (aktuell `Zombies 22 NPDRM Mess-EBOOT` installiert).
