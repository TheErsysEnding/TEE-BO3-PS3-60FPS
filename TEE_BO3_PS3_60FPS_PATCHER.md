# TEE BO3 PS3 60 FPS Patcher (inkl. BO2-Vergleich, SPE/SPURS- & P2P-Host-Analyse)

## 1. Projektziel & Problemstellung
**Call of Duty: Black Ops III (PS3 – Port von Beenox / Mercenary Technology, 2015)** läuft auf originaler PS3-Hardware katastrophal (~30–35 FPS im Schnitt, starkes Frame-Pacing-Ruckeln, extrem aggressive LOD-/Textur-Matschigkeit).

### Zentrale empirische Beobachtung (der wichtigste Hinweis!)
- Selbst mit extremem **RSX-Overclock (900 MHz GPU Core / 1000 MHz VRAM)** bringt ab ca. **+60 % GPU-Takt** mehr GPU-Leistung **nahezu keinen FPS-Gewinn mehr**.
- **Noch deutlicher im P2P-Online-Betrieb (sowohl in BO3 als auch in BO2 und älteren CoD-Teilen):**
  - Sobald die eigene PS3 **P2P-Lobby-Host** ist, brechen die FPS im Vergleich zum Non-Host massiv ein und der gesamte 900-MHz-RSX-Overclock-Vorteil verpufft!

### Technische Schlussfolgerung
Ab dem Punkt, an dem +60 % RSX-Takt nichts mehr bewirken, ist das Spiel **100 % CPU-/Bus-/Sync-limitiert** – konkret auf der **einen In-Order-PPE (Power Processing Element)** der PS3, verschärft durch:
1. **PPE-Mainthread-Flaschenhals** (Game-Loop, GSC-Script-VM, Scene-Traversal, Draw-Call-Submission an den RSX).
2. **P2P-Listen-Server (`SV_Frame`) läuft komplett auf der PPE** (alle 12–18 Spieler-Ticks, Hit-Reg/Lag-Comp, Physics/Collision-Traces und Delta-Snapshot-Kompression für jeden Client!).
3. **Unvollständige / ineffiziente SPE-Auslastung** durch den gehetzten Last-Gen-Port + mögliche **durch System-/Aufnahme-/SPURS-Reservierungen blockierte SPEs**.
4. **XDR-RAM-Latenzen & 512-KB-L2-Cache-Misses** auf der In-Order-PPE + ständiges Asset-Streaming-Thrashing in 256 MB XDR + 256 MB VRAM.

**Ziel von `TEE BO3 PS3 60 FPS Patcher`:**
Durch gezieltes **Reverse Engineering (`EBOOT.BIN` + `.sprx`)**, echtes **Live-Profiling auf der PS3** (PPE + SPURS/SPE-Auslastung) und einen **Runtime-SPRX-/EBOOT-Patcher** die PPE-Last massiv drücken, brachliegende/blockierte SPE-Kapazitäten nutzbar machen und das Spiel – gerade auch auf übertakteten RSX-Konsolen und als P2P-Host – Richtung **stabile 50–60 FPS** bringen!

---

## 2. Tiefenanalyse der offenen Kernfragen

### 2.1 Wie viele SPEs nutzt BO3 (und BO2) wirklich?
Auf der PS3 stehen Spielen maximal **6 User-SPEs** zur Verfügung (1 SPE ist deaktiviert für Yield, 1 SPE gehört dauerhaft dem Hypervisor/GameOS).
Die IW-/Treyarch-Engine nutzt Sonys **SPURS (`cellSpurs`)** als Task-Scheduler über die SPEs.

**Was bei BO2 vs. BO3 unbedingt per Live-Hook gemessen werden muss:**
- **Black Ops II (PS3):**
  - BO2 hatte zwei Features, die direkt CPU/SPE/RAM fressen:
    1. **Theater Mode (Kino):** Zeichnet während des Spiels kontinuierlich komprimierte **Demo-Snapshots** (Spieler-States, Inputs, Events) im RAM auf und lädt sie nach dem Match auf die Kino-Server hoch. Das ist *kein* klassischer H.264-Video-Encoder während des Spiels, sondern kontinuierliche **Snapshot-Serialisierung + Kompression + RAM-Ringbuffer-Schreiblast** (zusätzliche PPE- & Memory-Bandbreitenlast!).
    2. **YouTube-Livestreaming / `cellRec` (Video-Capture-PRX):** Wenn das Streaming-/Video-Recording-Modul aktiv/initialisiert ist, reserviert Sonys `cellRec` tatsächlich **1 dedizierte SPE** für den Echtzeit-Video-Encoder (und ~10–16 MB RAM). Auch wenn es nicht aktiv streamt, muss geprüft werden, ob BO2 diese SPE dauerhaft über `sys_spu_initialize` / `cellSpursInitializeWithAttribute` aus dem SPURS-Pool herausnimmt (z. B. SPURS nur auf **4 oder 5 SPEs** statt 6!).
  - **Test-Hypothese für BO2:** Wenn `cellSpursInitialize*` in BO2 nur mit `nSpus = 4` oder `5` aufgerufen wird (weil 1 SPE für `cellRec` / Audio `libaudio` / System reserviert wurde), lässt sich per `EBOOT`/SPRX-Hook testen, ob das Hochsetzen auf `nSpus = 5` bzw. `6` (bei deaktiviertem Recording/Livestream) den SPURS-Job-Durchsatz sofort erhöht!
- **Black Ops III (PS3):**
  - Theater Mode und Kampagne wurden auf PS3 gestrichen, **aber**:
    - Wurde `nSpus` im Beenox-Port trotzdem bei 4 oder 5 belassen?
    - Laufen neue Next-Gen-BO3-Systeme (Spezialisten-FX, Thrust-Physik, Scaleform/LUI-UI, neue Animations-Graphen, Streaming-Dekompression) überhaupt als **SPURS-Jobs**, oder hängen sie aus Port-Zeitdruck komplett auf der **PPE**?
    - Gibt es noch aktive Demo-/Telemetrie-/Recording-Stubs im Code, die umsonst jeden Frame mitlaufen?

### 2.2 Warum P2P-Hosting in JEDEM CoD die FPS (& 900-MHz-RSX-OC) killt
In der gesamten Quake-3-/IW-/Treyarch-Engine (CoD4 → WaW → BO1 → BO2 → BO3) gilt beim P2P-Hosting:
- **Non-Host (Client-only):**
  - Führt pro Frame nur `CL_Frame()` → `CG_DrawActiveFrame()` → `R_EndFrame()` aus.
  - Die PPE hat genug Luft, um die RSX-Command-Buffer (Pushbuffer) schnell genug zu füllen → dein **900-MHz-RSX / 1-GHz-VRAM** skaliert fast linear mit den FPS!
- **P2P-Host (Listen-Server + Client auf derselben PPE!):**
  - Zusätzlich zur kompletten Client-Pipeline führt die **PPE** in jedem Server-Tick (`SV_Frame()`, typisch 20 Hz, plus bursts bei Packet-Empfang) aus:
    1. **`G_RunFrame()`:** Komplette Server-Simulation für alle 12–18 Spieler, alle Projektile, Granaten, Killstreaks, Bots/Zombies, Triggers und **alle GSC-Server-Scripts** (auf der langsamen In-Order-PPE!).
    2. **Kollision & Lag-Compensation (`SV_Trace` / `G_LocationalTrace` / `G_Antilag`):** Bei jedem Schuss eines beliebigen Spielers in der Lobby spult der Host die Hitboxen aller Spieler zurück und rechnet Raycasts durch die Welt/Skelette.
    3. **`SV_SendClientMessages()` → `SV_BuildClientSnapshot()` → `MSG_WriteDeltaEntity()` + Huffman/Bit-Packing:** Für **jeden einzelnen der 11–17 Remote-Clients** muss der Host vergleichen, welche der bis zu 1024 Entities sich geändert haben, und einen eigenen komprimierten Delta-Snapshot paketieren und über `sys_net` verschicken!
  - **Folge:** Genau diese Arbeit läuft fast komplett **seriell auf der PPE** (oft sogar direkt im selben oder konkurrierenden Hardware-Thread wie das Render-Frontend!), verursacht massive **512-KB-L2-Cache-Verdrängung** (Server-Daten werfen Render-Daten aus dem L2-Cache!) und stiehlt der Render-Submission-Schleife pro Frame **5–15 ms PPE-Zeit**. Der 900-MHz-RSX wartet einfach leer!

---

## 3. Reverse-Engineering- & Profiling-Plan (Phase 1 — Messen statt Raten!)

Bevor auch nur ein einziger Performance-Patch blind geraten wird, bauen wir ein minimales **Diagnostik-SPRX-Plugin (`tee_bo3_prof.sprx`)** für BO3 (und optional BO2):

### 3.1 Statische Analyse (`EBOOT.BIN` entschlüsselt in Ghidra / IDA)
1. **Entschlüsseln:** `EBOOT.BIN` (z. B. BLES02166 / BLUS31527, letztes Update-Patch `1.07`) mit `scetool` / `unfself` in `.elf` umwandeln und in **Ghidra (PowerPC:BE:64:default)** laden.
2. **Syscall- & Import-Audit (sofortige Antworten in <15 Min!):**
   - Nach Imports/FNIDs suchen:
     - `cellSpursInitialize`, `cellSpursInitializeWithAttribute`, `cellSpursInitializeWithAttribute2` → **Exakte `nSpus`-Anzahl, `spuPriority`, `ppuPriority` auslesen!**
     - `sys_spu_initialize`, `sys_spu_thread_group_create`, `sys_raw_spu_create` → **Welche Subsysteme reservieren eigene SPEs neben SPURS?**
     - `cellRecOpen` / `cellRecStart` / `cellSysmoduleLoadModule(CELL_SYSMODULE_REC)` → **Prüfen, ob Video-Recording-PRX oder Audio-SPU überhaupt geladen wird.**
     - `cellGcmSetFlipMode`, `cellGcmSetWaitFlip`, `cellGcmFinish` → **Wo genau wartet die PPE synchron auf den RSX?**
3. **DVAR- & String-Tabelle dumpen:**
   - Die CoD-Engine registriert alle DVARs über `Dvar_RegisterBool` / `Dvar_RegisterInt` / `Dvar_RegisterFloat` mit Klartextnamen im `.rodata`-Segment!
   - Mit einem kleinen Ghidra-Python-Skript **alle DVAR-Namen + Standardwerte + Speicheradressen** komplett dumpen:
     - Renderer: `r_lodBiasRigid`, `r_lodScaleRigid`, `r_lodBiasSkinned`, `r_zfar`, `r_fog`, `r_smp_backend`, `r_smp_worker`, `r_gfxopt_*`, `r_dlightLimit`, `sm_enable`, `sm_maxLights`, `fx_draw`, `fx_marks`, `ragdoll_enable`, `r_vsync`, `com_maxfps`, `r_aaAlpha`, `r_postfx*`, `r_bloom*`, `r_dof_enable`.
     - Server/Host/Demo: `sv_fps`, `demo_enabled`, `demo_record*`, `net_queue*`, `cl_maxpackets`, `g_antilag`.
     - SPU/Worker: `sys_spu*`, `r_spu*`, `spurs*`, `phys_spu*`, `fx_spu*`.

### 3.2 Live-Profiler auf echter PS3 (und RPCS3)
Unser leichtgewichtiges `tee_bo3_prof.sprx` hängt sich an 5 Schlüsselstellen ein und zeigt ein kleines On-Screen-Overlay (oder schreibt per UDP/TCP an den PC):
1. **PPE-Frame-Breakdown (`mftb` @ 79,8 MHz Timebase):**
   - `Frame Total (ms)`
   - `CL_Frame / Game Logic (ms)`
   - `SV_Frame (ms)` (Host-Overhead direkt sichtbar: 0 ms als Client vs. X ms als Host!)
   - `SV_SendClientMessages / Snapshot-Build (ms)`
   - `R_EndFrame / Frontend Draw-Call-Submission (ms)`
   - `RSX Wait / Flip Stall (ms)`
2. **Echte SPE-Auslastung (SPURS Performance Counters / `cellSpursGetInfo` / Raw-SPU-Status):**
   - Wie viele SPEs sind aktiv (`nSpus`)?
   - Wie viel % der Zeit sind die SPURS-SPEs **busy vs. idle**?
   - Welche SPURS-Tasksets/Jobchains laufen pro Frame (Skinning, Culling, FX, Audio, Decomp)?
3. **Speicher-Telemetrie:**
   - `sys_memory_get_user_memory_size` + Streaming-Queue-Stalls.

---

## 4. Konkrete Optimierungs-Hebel (Phase 2 — Der 60-FPS-Patcher)

Je nachdem, was das Live-Profiling in Phase 1 als Top-Engpässe beweist, greift der Patcher modular auf **4 Ebenen**:

### Ebene A: Sofort-Gewinn — DVAR- & Render-Frontend-Tuning (entlastet die PPE massiv!)
> **Wichtiges Prinzip:** Nicht bloß Pixel-Shader billiger machen (das entlastet nur den 900-MHz-RSX, der sich eh langweilt!), sondern **Draw-Calls, Shadow-Passes und Entity-Updates reduzieren**, damit die **PPE** schneller fertig wird!

- **Shadow-Map-Passes reduzieren / cappen (`sm_enable`, `sm_sunSampleSizeNear`, `sm_maxLights`, `r_dlightLimit`):**
  Jeder Shadow-Map-Pass zwingt die **PPE**, die gesamte Szene ein zweites/drittes Mal zu traversieren und Draw-Calls zu submitten! Das Abschalten oder Reduzieren dynamischer Schatten spart oft **30–40 % PPE-Render-Frontend-Zeit** auf einen Schlag!
- **Draw-Call- & Scene-Culling verschärfen:**
  - `r_lodBiasRigid` / `r_lodScaleRigid` / `r_lodBiasSkinned` (früheres Umschalten auf einfachere Geometrie-LODs reduziert sowohl Vertex-Submission als auch Skinning-Jobs).
  - `fx_marks` / `fx_marks_ents` / `fx_marks_smodels` (Decals & Einschusslöcher erzeugen hunderte Extra-Draw-Calls), `ragdoll_max_simulating` reduzieren, unnötige Detail-Partikel cappen.
  - `r_zfar` (intelligente maximale Sichtweite pro Map, falls die Engine weit hinter Nebel/Wänden weiter rendert).
- **Post-Processing / VSync / Frame-Pacing:**
  - Unnötige Fullscreen-Passes (`r_dof_enable`, `r_motionblur`, `r_glow`, doppelte Blit-Passes) entfernen.
  - Sauberes `com_maxfps 60` + `r_vsync` (Triple-Buffering / Tear-Control prüfen, damit die PPE nicht unnötig am `gcmSetWaitFlip` stallt!).

### Ebene B: P2P-Host-Entlastung & „Host-FPS-Fix“ (BO3 & BO2!)
Wenn das Profiling bestätigt, dass `SV_Frame` + `SV_SendClientMessages` beim Host die PPE killen:
1. **Demo-/Theater-/Telemetrie-Overhead komplett ausknipsen:**
   - Alle noch laufenden Demo-Snapshot-Hooks (`demo_enabled`, `SV_RecordDemo`, Analytics/Telemetry-Buffer) per Binary-Patch (`blr`) direkt überspringen.
   - In BO2: Unbenutzte `cellRec`-Livestream-SPU-Reservierung deaktivieren (sofern beim Start reserviert) und die SPE für SPURS freigeben!
2. **Host-PPE-Hotspots optimieren (Code-Caves / SPRX-Detours):**
   - `SV_BuildClientSnapshot` / `MSG_WriteDeltaEntity`: In der CoD-Engine iteriert diese Schleife extrem cache-unfreundlich über bis zu 1024 Entities × 12–18 Clients.
   - Optimierungen:
     - **Prefetching (`dcbt`)** in der Entity-Delta-Schleife (bei der In-Order-PPE reduziert richtig platziertes `dcbt` L2-Cache-Misses oft um 30–50 %!).
     - **P2P-Snapshot-Throttling / Priorisierung:** Unwichtige, weit entfernte oder unveränderte statische Entities seltener diffen (ohne Hit-Reg oder Spieler-Bewegung anzutasten!).
     - **Thread-Affinität / PPU-SMT (2 Hardware-Threads der PPE!):** Die PS3-PPE hat **2 Hardware-Threads (SMT)**! Prüfen, ob `SV_Frame` (Server) und `R_EndFrame` (Render-Frontend) auf denselben PPU-Thread serialisiert sind oder sauber parallel auf beiden PPU-SMT-Threads laufen können (inkl. Lock-Contention-Check).
3. **Königsklasse — Host-Snapshot-Kompression & Entity-Diffing auf eine freie SPE auslagern!**
   - **Das ist die perfekte SPU-Aufgabe für dein SPE-Know-how:**
     - Die Delta-Berechnung (`oldEntity[1024]` vs. `newEntity[1024]`) + Bitstream-Packing / Huffman-Kompression für alle 12–18 Clients ist **100 % datenparallel, braucht fast keine Pointer-Chases und passt locker in 256 KB Local Store**!
     - Wenn wir per SPRX eine **freie SPE** (oder einen sauberen **SPURS-Job** im bestehenden SPURS-Pool!) nutzen, der `MSG_WriteDeltaEntity` + Bit-Packing asynchron für alle Clients wegrechnet, während die PPE weiter den Frame an den 900-MHz-RSX füttert, verschwindet ein Großteil des **P2P-Host-FPS-Verlusts** komplett!

### Ebene C: Freie SPEs & SPURS-Auslastung in BO3 optimieren
1. **SPURS-SPE-Count prüfen & hochdrehen:**
   - Falls BO3 z. B. nur 4 oder 5 SPEs an SPURS gibt (oder 1 SPE für ein totes/ungenutztes Systemmodul abzwackt), testen wir das Hochsetzen auf die vollen **5–6 SPEs** (unter Beachtung, dass `libaudio` keine eigene SPE klaut bzw. sauber koexistiert).
2. **PPE-Hotspots gezielt in eigene SPURS-Jobs / SPE-Worker verschieben:**
   - Kandidaten (erst nach Profiling verifizieren!):
     - **Asset-/FastFile-Dekompression (`zlib` / `inflate`):** Falls BO3 beim Nachladen während des Spiels auf der PPE dekomprimiert → auf SPE auslagern (eliminiert Streaming-Mikroruckler!).
     - **Partikel-Simulation / Skinning / Frustum-Culling:** Falls Beenox neue BO3-FX oder Bone-Transforms auf der PPE gelassen hat → per SPRX-Hook an einen SPE-Worker delegieren.
     - **P2P-Host-Snapshot-Packing** (siehe Ebene B).

### Ebene D: RSX-Overclock-Synergie (für 900 MHz GPU / 1 GHz VRAM)
- Sobald die PPE-Submission-Zeit von ~28 ms unter **16,6 ms** gedrückt ist, greift dein **900-MHz-RSX / 1-GHz-VRAM-Overclock** endlich wieder voll!
- Optional kann der Patcher dann sogar **zwei Profile** anbieten:
  1. **Stock-PS3-60FPS-Modus:** Aggressivere Render-/FX-Reduktion + PPE-Entlastung für stabile 55–60 FPS auch ohne OC.
  2. **OC-60FPS-Quality-Modus (für 700–900 MHz RSX):** Schärfere interne Auflösung (`r_scaleViewport` / dynamisches Scaling hochsetzen, höhere Mip-Schärfe `r_picmip` / Anisotropic Filtering auf dem RSX), weil der übertaktete RSX dafür massig Luft hat, sobald die PPE entlastet ist!

---

## 5. Technischer Aufbau des Patchers (`TEE-BO3-PS3-60FPS`)

### Geplante Komponenten
1. **`tools/bo3_dump_dvars.py` (Ghidra-Skript):**
   - Extrahiert aus der entschlüsselten `EBOOT.BIN` automatisch alle DVAR-Adressen, `cellSpursInitialize`-Callsites, `SV_Frame` / `R_EndFrame` / `CL_Frame`-Offsets (multi-region-fähig für `BLES02166`, `BLUS31527`, `NPUB`/`NPEB`).
2. **`sprx/tee_bo3_patcher.sprx` (PS3-PRX-Plugin, geladen über `EBOOT.BIN`-Import oder webMAN/Boot-Plugins):**
   - **Modul 1 – Live-Profiler (`prof.c`):** Misst `mftb`-Timings (Frame, Game, Host `SV_Frame`, Render-Frontend, RSX-Wait) + SPURS-SPE-Auslastung + FPS-Graph.
   - **Modul 2 – DVAR- & Engine-Tuner (`dvar_patch.c`):** Wendet Profile (Stock-60FPS, OC-60FPS-Sharp, Host-Boost) live an, umschaltbar per Controller-Combo (z. B. `L3+R3+SELECT`).
   - **Modul 3 – Host- & PPE-Detours (`hooks.S` / `hooks.c`):** PPC64-Trampolines für `SV_Frame`, Demo-Kill, `dcbt`-optimierte Loops und RSX-Flip-Sync.
   - **Modul 4 – SPE-Offload-Engine (`spu_host_pack.c` / `spu_decomp.c`):** Eigene `spu-gcc`-Kernels (eingebunden als SPURS-Jobs oder dedizierter SPU-Thread, je nach Ergebnis des `nSpus`-Audits!).
3. **`patcher/` (PC-Tool / PS3-PKG-Installer):**
   - Patcht `EBOOT.BIN` sauber für automatisches Laden von `tee_bo3_patcher.sprx` (inkl. Backup & Checksum-Prüfung, ohne urheberrechtlich geschützte Spieldateien zu verteilen!).

---

## 6. Konkrete erste Schritte zum Starten
1. **Entschlüsselte `EBOOT.BIN` von BO3 PS3 (und optional BO2 PS3 zum Vergleich)** bereitstellen (lokal auf deinem PC – nicht ins Repo committen!).
2. **Audit #1 (15 Minuten):** `cellSpurs*`, `sys_spu*` und `cellRec*` Aufrufe in beiden `EBOOT.BIN`s vergleichen → **Beantwortet sofort schwarz auf weiß, wie viele SPEs BO2 und BO3 reservieren und ob 1 SPE brachliegt / vom Recorder belegt ist!**
3. **Audit #2 (30 Minuten):** DVAR-Tabelle + `SV_Frame` / `SV_SendClientMessages` / `R_EndFrame` in Ghidra lokalisieren.
4. **Prototyp `tee_bo3_prof.sprx` bauen & auf deiner 900-MHz-OC-PS3 laufen lassen:**
   - Einmal als **Non-Host** messen, einmal als **P2P-Host** messen → exakte Millisekunden-Differenz pro Funktion ablesen.
   - Danach gezielt die Top-3-PPE-Fresser abschalten, optimieren oder auf eine SPE schieben!

> **Hinweis zu Online-Play:** Änderungen an Spiel-Binaries / SPRX-Plugins auf PSN bergen immer ein Ban-Risiko – Entwickeln & Testen immer zuerst in **Private Matches / LAN / Custom-Servern / Offline-Bots & Zombies**!
