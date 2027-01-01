# Hier geht es weiter (Stand 2027-01-01, 15:00 — Version 24 FINAL abgeschlossen!)
Alle Messreihen und Stabilitätstests für **Version 24** sind abgeschlossen. Einzelheiten jedes Teils: `build/wf2/READY.md` (Grafik), `build/wf1/READY2.md` (Prozessor), `TECHNIK.md`.

> **Hinweis (Urlaubspause):** Bis Ende Januar (ca. 2–4 Wochen) kommen voraussichtlich keine neuen Updates. **PS3HEN-Support ist in Version 24 bereits fertig und live auf einer echten HEN-Konsole (4.90 CEX PS3HEN 3.2.2) verifiziert!** Nach der Pause geht es mit Delta-Patcher, Optik, The-Giant-/Stock-RSX-Optimierungen und Multiplayer weiter.

## Version 24 FINAL (fertig gebaut & vollständig verifiziert)
- **Spiel-EBOOT (ohne Messwerkzeug, NPDRM `type=0x8`):** `PS3/Zombies 24 Zum Spielen/EBOOT.BIN` (`7.232.208` Bytes, SHA-256 `568cc4a4eff05d363febb6df1da1eb8ec7d6ba63828ef621e8dcdf8de1a37ceb`), gebaut mit `src/play.sh` aus `build/patch/zm_t45.elf` (`hi=d77300` kompaktes RAM-Layout, **500 KB freier Spielspeicher** im Betrieb, **119 Teile**, **8.653 geänderte Worte**, `0x7c80b0` übersprungen, `make_self_npdrm` mit `EP0002-BLES02166_00-BLACKOPS3TU50000`). `signcheck.py` (alle 8 Segmente `True`), 0 `tee_bo3`-Referenzen & RPCS3-Starttest bestanden.
- **Mess-EBOOT (NPDRM `type=0x8`, gefixter Controller):** `PS3/Zombies 24 NPDRM Mess-EBOOT/EBOOT.BIN` (`7.234.864` Bytes, SHA-256 `a33b5e3cb3b23550688c487e0617149ad5625be69679ba6f9d9d2ef7ff5fdd5d`, 8/8 `signcheck` `True`).
- **Release-PKG (lokal auf PC, nicht im Repo):** `PS3/Zombies 24 PKG/TEE-BO3-PS3-60FPS-v24-BLES02166.pkg` (`7.233.248` Bytes, SHA-256 `622f41bf2e4fc9e9192e5be2bb80b4f4916e126815a5611a24b7555a06fb2198`, gebaut mit `build/live/v24/make_pkg.py` als `ContentType=0x04` GameData / `PackageType=0x08` Overwrite — aktualisiert ausschließlich `USRDIR/EBOOT.BIN` + identische 1.07-`PARAM.SFO`, ohne bestehende Update-1.07-Dateien zu löschen; Retail-AES-CTR-Entschlüsselung & SHA-1-Footer verifiziert).
- **Rezept & Build:** `build/live/t45.json`, `build/live/v24/build_t45.sh`, `build/live/v24/part_pmkn.json`, `build/live/v24/make_pkg.py`, `src/crowdbase_hard.py`.
- **Was gegenüber Version 23 neu eingebaut wurde:**
  1. **`pm_kn` (`build/live/v24/part_pmkn.json` aus `wf1/r2_server/pm/`, SPE Job-Queue-Kernel, 27 Stellen + 1.920 B `kn.S`, 0 B Extra-Arbeitsspeicher):** Stoppt das 214×/Frame nutzlose Spin-Requeuing blockierter `r_model_skin`-Jobs, senkt die Job-Übernahme von 26 → 9 DMA-Transfers, lädt das nächste SPE-Programm vorab und fragt Warteschlangen ohne Bus-Lärm ab.
     - Offline-Multi-SPE-Simulator (`pmtest.py`, `kn_ip` In-Place-Form): **200 Durchläufe, 2,11 Mio. Schritte, 0 Fehler**.
     - Interleaved Live-A/B unter „Unsterbliche Horde“-Dauerfeuer (`logs/v24_pm_kernel_ab.log`): **+1,8 FPS** im echten Bild (`57,0 → 58,8 FPS`, Main-Thread-Szene `-1,16 ms`), **+2,1 FPS** reine CPU+SPE (`56,8 → 58,9 FPS`, `SPE_starve 30,3 % → 17,8 %`), 4/4 Runden gewonnen.
  2. **Neuer „Unsterbliche Horde“-Stresstest (`src/crowdbase_hard.py`):** Fixiert alle ~20+ lebenden Zombies auf `32.767 HP` vor jedem 3,5-Sekunden-Minigun-Dauerfeuer, sodass während des Tests 0 Zombies sterben und durchgehend volle Kampf-, Effekt-, KI- und Trefferlast anliegt.
  3. **Hardware-RSX-Voruntersuchung (`logs/v24_probe.log`):** `boundsbench` bestätigte RSX-Hardware-Depth-Bounds-Test (`0,017×` Kosten / `98,3 %` früh verworfen bei `0,000 ms` Overhead) für künftige Effekt-Optimierungen (nach der Urlaubspause).
- **Standard-Benchmark `crowdbase.py 4` auf `.101` (`logs/v24_t45_bench.log`, Runde 20, volle Horde):**
  - **700/850 (OC):** ruhig **59,9 FPS** (`16,7 ms`), Minigun-Dauerfeuer **58,5 FPS** (`17,1 ms`, **+0,6 FPS** ggü. v23 `57,9`, Runde 3: **59,8 FPS**!).
  - **500/650 (Stock):** ruhig **59,9 FPS** (`16,7 ms`), Minigun-Dauerfeuer **54,6 FPS** (`18,3 ms`, Spitze **56,5 FPS**!).
- **Unsterbliche Horde `crowdbase_hard.py 4` auf `.101` (`logs/v24_t45_bench.log`, 20+ unsterbliche Zombies, 0 Kills):**
  - **700/850 (OC):** ruhig **59,9 FPS** (`16,69 ms`), HART Dauerfeuer **57,6 FPS** (`17,36 ms`, **+1,5 FPS / -0,45 ms** ggü. v23 `56,1 FPS`; Main-Thread-Szene `-1,47 ms` auf `14,17 ms`!).
  - **500/650 (Stock):** ruhig **60,0 FPS** (`16,68 ms`), HART Dauerfeuer **53,9 FPS** (`18,55 ms`, 100 % RSX-limitiert bei `0,11 %` RSX-Leerlauf; CPU+SPE laufen bei **59,1 FPS**).
- **Vollständige Stabilitätstests auf `.101` (`bo3zmt45s`) — alle bestanden (`ALL_V24_STABILITY_OK`, 43 min 44 s Laufzeit):**
  - **31-Minuten-Dauerlauf (`logs/soak_v24_700.log` + `logs/soak_v24_500.log`, 46 Runden, alle 12 Waffen, Granaten, Nachladen, Pause & Bewegung):**
    - 15,4 min @ 700/850 (23 Runden): Feuer+Laufen **60,0 FPS**, Umsehen **59,9 FPS**, freier Speicher durchgehend **500 KB**!
    - 15,4 min @ 500/650 Stock (23 Runden): Feuer+Laufen **56,6 FPS**, Umsehen **57,5 FPS**, freier Speicher durchgehend **500 KB**!
    - Post-Soak `v20check` + `v24check`: `Eckpunktprogramme [127, 153, 42, 4] richtig`, `unbekannte Figurenprogramme 0 | Grenze richtig`, `anw: 9,57 Mio. Entitäten`, `glow1: 120.760 Frames (0 unbekannt)`, `down: 121.179/121.179 Frames (100 %, 0 Fallbacks)`. Screenshots (`v24_*`, `soak_v24_*`) alle sauber, 0 Grafikfehler.
  - **Tod → Game Over → Lobby → Neues Match + 2× Kaltneustart (`logs/stab_restarts_t45.log`):** alle bestanden, 0 Hänger, `v20check` + `v24check` nach jedem Kaltneustart 0 Fehler.
- **PS3HEN-Verifikation (4.90 CEX PS3HEN 3.2.2, 500/650 Stock, `logs/v24_hen_soe_bench.log`):**
  - **Dieselbe eine `TEE-BO3-PS3-60FPS-v24-BLES02166.pkg`** installiert sauber über Update 1.07 auf CFW **und** PS3HEN (löscht keine 1.07-Dateien), startet sofort, **Online-Zombies funktioniert** und **alle 119 Teile** sind zu 100 % aktiv!
  - **1:1-Vergleich Shadows of Evil (Runde 20, volle Horde, 500/650 Stock):**
    - `crowdbase 4`: ruhig **59,8 FPS** (`16,7 ms`, vs. DEX/CFW `59,9`), Minigun Dauerfeuer **52,4 FPS** (Spitze `56,6`, mit aktivem webMAN-FPS-Overlay).
    - `crowdbase_hard 4` (Unsterbliche Horde, 20+ Zombies, 0 Kills): ruhig **59,6 FPS** (`16,78 ms`), HART Dauerfeuer **53,6 FPS** (`18,65 ms`, R2 `54,5`) — praktisch **100 % identisch** zu DEX/CFW (`53,9 FPS` / `18,55 ms`, nur `0,10 ms` Differenz)!
  - **The Giant (`zm_factory`, 500/650 Stock auf HEN):** Richtung Teleporter **59,9 FPS** (`15,95 ms` 3D); offener Hof Richtung Uhrturm + Zombies **44,9 FPS** (`21,60 ms` 3D, `RSX_idle = 0,00 %` -> reines 500-MHz-RSX-Limit durch `LIT 6,06 ms` + `TRANS 2,54 ms` im offenen Hof; bei 700/850 OC rechnerisch ~15,4 ms = 60 FPS).

## Nächste Schritte (nach der Urlaubspause ab Ende Januar)
1. **Eigenständiger Nutzer-Patcher** (Delta-Patcher statt Spieldateien für sicheren öffentlichen GitHub-Download).
2. **RSX-Optimierung für 500/650 Stock & HEN (u. a. The Giant Hof `LIT 6,06 ms` / `TRANS 2,54 ms`):** Dynamischer RSX-Depth-Bounds-Test (`wf2/fx/lit/pc/dbt`) / Sprite-Meshes (`wf2/mem/mesh`) / `TRANS`-Shader.
3. **Schrittweise Optik-Verbesserung (Schärfe & Farbdynamik):** 32×32×32 Color-Cube-LUT (`0x2e50000`) / eigener `CCU`-Shader (`0,00 ms` GPU-Aufpreis).
4. **Co-op-Host-PPU/SMT-Optimierung & Multiplayer.**

## Konsolenstand (Stand 2027-01-01, 17:40)
- Testkonsole (DEX/CFW): sauber im XMB, 500/650 MHz (`bo3zmt45s`).
- Hauptkonsole (CFW): v24-PKG erfolgreich installiert & getestet.
- HEN-Konsole (4.90 CEX PS3HEN 3.2.2): sauber im XMB mit finaler `Zombies 24 Zum Spielen/EBOOT.BIN` (ohne Mess-SPRX).
