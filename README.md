# TEE-BO3-PS3-60FPS

Performance-Patch für *Call of Duty: Black Ops III* auf der PlayStation 3 (BLES02166, Update 1.07).

**[English version below](#english)**

> **Status & Urlaubspause:** Der Patch betrifft aktuell **nur den Zombies-Modus** und braucht zwingend eine **PS3 mit DEX-Firmware** (bzw. PEX/CFW).
> **Hinweis:** Aufgrund einer Urlaubspause werden **bis Ende Januar (ca. 2–4 Wochen) voraussichtlich keine neuen Updates** erscheinen — und **noch kein HEN-Support** (obwohl HEN technisch schnell machbar wäre). Nach der Pause geht es direkt weiter!

## Ergebnisse

Gemessen auf einer echten PS3, offline, Karte Shadows of Evil, Bildausgabe 1080p. Das Spiel selbst begrenzt sich auf 60 FPS.

### Härteste Szene: Minigun in die volle Horde (Version 24)

| Situation | Original, normal (500/650) | Version 19, normal | Version 23, normal | **Version 24, normal** | Original, übertaktet (700/850) | Version 23, übertaktet | **Version 24, übertaktet** |
|---|---|---|---|---|---|---|---|
| Volle Horde im Bild, ohne Schuss | 32,4 FPS | 43,2 FPS | 59,9 FPS | **59,9–60,0 FPS (+85 %, 60-FPS-Cap!)** | 38,8 FPS | 59,9–60,0 FPS | **59,9–60,0 FPS (+55 %, 60-FPS-Cap!)** |
| Dauerfeuer mit der Minigun („Todbringer“) | 27,1 FPS | 36,1 FPS | 54,5 FPS | **54,6 FPS (+101 %!)** *(Spitze **56,5**)* | 28,6 FPS | 57,9 FPS | **58,5 FPS (+105 %!)** *(R3: **59,8 FPS**!)* |
| **Stresstest „Unsterbliche Horde“** *(20+ Zombies, 0 Kills in 3,5 s Dauerfeuer)* | — | — | 54,3 FPS | **53,9 FPS** *(100 % RSX-Limit; CPU+SPE 59,1)* | — | 56,1 FPS | **57,6 FPS (+1,5 FPS vs. v23!)** |

Mittelwerte aus vier Durchgängen in Runde 20 mit **Version 24 (`bo3zmt45s`, 119 Teile, 8.653 geänderte Worte)**. Im Standardtakt (500/650 MHz) verdoppelt Version 24 die Bildrate im Minigun-Dauerfeuer auf **54,6 FPS (+101 %)** und hält die ruhige Horde am **60-FPS-Cap (59,9–60,0 FPS)**. Übertaktet (700/850 MHz) erreicht selbst das Dauerfeuer im Schnitt **58,5 FPS** (Runde 3: **59,8 FPS**) — und selbst im neuen „Unsterbliche Horde“-Stresstest (bei dem über 20 Zombies per 32.767 HP nicht sterben und durchgehend volle Kampf-, Treffer- und Partikellast erzeugen) springt Version 24 dank des neuen SPE-Job-Queue-Kernels `pm_kn` um **+1,5 FPS** auf **57,6 FPS**.

### Stabilität & Dauerlauf (Version 24)

- **31-Minuten-Dauerlauf** (46 Runden mit 12 Waffen, Granaten, Nachladen, Pause & Bewegung):
  - 15,4 min bei 700/850 MHz (23 Runden): **60,0 FPS** (Feuer+Laufen), **59,9 FPS** (Umsehen)
  - 15,4 min bei 500/650 MHz Standardtakt (23 Runden): **56,6 FPS** (Feuer+Laufen), **57,5 FPS** (Umsehen)
  - Freier Spielspeicher dank kompaktem Layout (`hi=d77300`) durchgehend konstant bei **500 KB** (+320 KB ggü. v22, kein Speicherleck), 0 Hänger, 0 Grafikfehler.
- **Weitere Prüfungen bestanden:** Tod → Game Over → Lobby → neues Match, 2× Kaltneustart, `v20check` + `v24check` fehlerfrei (über 121.179 Frames geprüft).
- **Neu in Version 24:**
  - **`pm_kn` (SPE Job-Queue-Kernel):** Stoppt das 214×/Frame nutzlose Spin-Requeuing blockierter `r_model_skin`-Aufträge, senkt die Job-Übernahme von 26 auf 9 DMA-Transfers, lädt das nächste SPE-Programm vorab und fragt Warteschlangen ohne Bus-Lärm ab (`SPE_starve` von `30,3 % → 17,8 %`, Main-Thread-Szene `-1,16 bis -1,47 ms`).
  - **„Unsterbliche Horde“-Benchmark (`crowdbase_hard.py`):** Misst echtes Dauerfeuer mitten in eine 20+-Zombie-Horde ohne vorzeitige Kills.
- **Highlights aus Version 23 (enthalten):**
  - `rep` (RSX Occlusion Reports im VRAM, `0,41 → 0,13 µs`), `glow1` (1-Zyklus-8-Bit-Glow-Read), `down` (zusammengelegter Post-Processing-Downsample-Pass, 100 % Trefferquote), `anw` (Main-Thread-Animations-Overlap, >9,5 Mio. Entitäten), kompaktes RAM-Layout (`+320 KB` freier Speicher) & NPDRM-Signierung (`type=0x8`).

### Runde 20, bis zu 21 Zombies gleichzeitig, älterer Vergleich (Version 19)

Takt GPU/VRAM: „normal“ ist 500/650 MHz, „übertaktet“ ist 700/850 MHz.

| Situation | Original, normal | Patch (v19), normal | Original, übertaktet | Patch (v19), übertaktet |
|---|---|---|---|---|
| Stehen | 32,1 FPS | **41,9 FPS** | 35,1 FPS | **48,6 FPS** |
| Schießen | 34,5 FPS | **42,8 FPS** | 33,8 FPS | **46,3 FPS** |
| Laufen | 32,3 FPS | **43,1 FPS** | 34,5 FPS | **48,0 FPS** |
| Umsehen | 39,3 FPS | **50,1 FPS** | 37,9 FPS | **52,5 FPS** |
| **Durchschnitt** | 34,3 FPS | **44,3 FPS (+29 %)** | 35,3 FPS | **48,7 FPS (+38 %)** |

### Wenn Zombies getroffen werden

Jeder Treffer löst Effekte, Treffertests, Skripte und Statistik auf einmal aus. Deshalb fallen die FPS, sobald ein Schuss trifft, schon bei einem einzelnen Zombie. Der größte Einzelposten sind die Blut- und Einschlageffekte, beim Dauerfeuer kommt die Anzeige von Punkten und Munition dazu.

| Ein Zombie unter Beschuss | Original, normal | Patch (v18), normal | Original, übertaktet | Patch (v18), übertaktet |
|---|---|---|---|---|
| Freie Stelle der Karte | 48 FPS | **54 FPS** | 48 FPS | **67 FPS** |
| Aufwendige Stelle der Karte | 39 FPS | **41 FPS** | 43 FPS | **54 FPS** |

Gemessen mit Version 18, die 60-FPS-Grenze des Spiels war dafür aufgehoben.

### Bildqualität

Standbilder mit und ohne Patch wurden Pixel für Pixel verglichen, auch mit einer vollen Zombie-Horde direkt vor der Kamera. Unterschiede gibt es nur an einzelnen Bildpunkten. Mit bloßem Auge sind sie nicht zu sehen, und zwischen zwei Bildern des Originals sind sie ähnlich groß. Auflösung, Texturen und Effekte bleiben, wie sie sind.

## Was wird verändert?

- Nur eine Datei: die `EBOOT.BIN` des Zombies-Modus. In Version 24 sind **119 geprüfte Optimierungsteile** eingebaut (**8.653 geänderte Worte** plus eigener PPU-/SPE-Code).
- Karten, Texturen, Modelle und Sounds bleiben unverändert.
- Zum Spielen ist kein Plugin nötig. Ein eigenes SPRX gibt es nur als Messwerkzeug für die Entwicklung.
- In diesem Repo liegen **keine Spieldateien** und keine fertigen `EBOOT.BIN`/`.pkg`-Dateien. Der fertige Patcher soll die EBOOT aus dem eigenen Spiel umbauen.

Woher der Gewinn kommt:

- Zombies und andere Figuren werden auf dem Grafikchip mit deutlich weniger Rechenschritten gezeichnet, zusätzlich werden 195 Eckpunktprogramme neu geordnet und verkürzt.
- Die Zeichenprogramme von Blut, Rauch, Feuer und Regen werden kurz vor dem Zeichnen auf einer SPE um überflüssige Rechenschritte gekürzt; transparente Ränder von Effekt-Sprites werden beschnitten und unnötige Tiefenkopien eingespart.
- Verdeckte bewegliche Modelle, leere Lampen- und Schattengeometrie sowie nicht sichtbare Bereiche werden vorab aussortiert; Occlusion-Reports laufen im schnellen RSX-VRAM.
- SPE-Programme (`entity_offload_spu`, `fx_update_portalled`, `nuge_physics`, `r_draw_lit`, `r_dpvs_*`) nutzen Zeilencaches und Bündelung statt zehntausender kleiner XDR-DMA-Einzelzugriffe.
- Der eigene SPE-Job-Queue-Kernel (`pm_kn`) verhindert endloses Spin-Requeuing blockierter Skinning-Jobs und senkt den DMA-Overhead pro Auftragsübernahme von 26 auf 9 Transfers.
- Der Hauptthread der CPU arbeitet weiter, statt auf andere Prozessoren zu warten (inkl. vorgezogener Animationen in Physik-Wartezeiten).

## Voraussetzungen

- *Black Ops III* BLES02166 mit Update 1.07
- **PS3 mit DEX-/PEX-CFW, zwingend.** Getestet auf Firmware 4.93 PEX.
- **HEN wird noch nicht unterstützt** (folgt nach der Urlaubspause ab Ende Januar — technisch schnell umsetzbar).
- Übertakten ist nicht nötig (bereits im Standardtakt ~60 FPS ruhig und ~55–57 FPS im Gefecht).

## Wohin kommt die Datei auf der PS3?

Die gepatchte `EBOOT.BIN` ersetzt diese Datei:

```
/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN
```

Vorher das Original sichern oder umbenennen. Das Spiel startet damit direkt in den Zombies-Modus. Für den Multiplayer kommt das Original wieder an seinen Platz.

Bitte nur offline spielen. Der Patch ist nur offline getestet, und online kann eine veränderte EBOOT zum Bann führen.

## Was noch fehlt (nach der Urlaubspause ab Ende Januar)

- **HEN-Unterstützung**
- **Eigenständiger Patcher**, den jeder auf sein eigenes Spiel anwenden kann
- Optionale Schärfe- und Farbverbesserungen (Color-Cube LUT / `CCU`-Shader)
- RSX-Depth-Bounds-Test / Sprite-Meshes für noch mehr Reserven im 500/650-Standardtakt
- Messungen im Splitscreen und auf weiteren DLC-Karten
- **Multiplayer**

## Technik

- BO3 fordert von sich aus schon alle sechs SPEs an. Mehr SPEs freizuschalten bringt also nichts.
- Der finale Stand von **Version 24** (Quellcode, Messwerte, Rezepte, Plan) liegt in [dev](dev), der Einstieg ist [GEMINI.md](GEMINI.md). Ohne das eigene Spiel lässt er sich nicht bauen.
- Die ursprüngliche Planung steht in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). Sie entstand vor den Messungen und ist an einigen Stellen überholt.

---

## English

Performance patch for *Call of Duty: Black Ops III* on PlayStation 3 (BLES02166, update 1.07).

> **Status & Vacation Break:** The patch currently affects **Zombies mode only** and requires a **PS3 running DEX/PEX CFW**.
> **Notice:** Due to a vacation break, there will likely be **no updates for ~2–4 weeks until the end of January**, and **no HEN support yet** (even though HEN support is technically straightforward to add). Development will resume right after the break!

### Results

Measured on a real PS3, offline, map Shadows of Evil, 1080p video output. The game itself is capped at 60 FPS.

**Hardest scene: minigun into the full horde (Version 24)**

| Situation | Original, stock (500/650) | Version 19, stock | Version 23, stock | **Version 24, stock** | Original, overclocked (700/850) | Version 23, overclocked | **Version 24, overclocked** |
|---|---|---|---|---|---|---|---|
| Full horde on screen, not shooting | 32.4 FPS | 43.2 FPS | 59.9 FPS | **59.9–60.0 FPS (+85%, 60 FPS cap!)** | 38.8 FPS | 59.9–60.0 FPS | **59.9–60.0 FPS (+55%, 60 FPS cap!)** |
| Continuous minigun fire ("Death Machine") | 27.1 FPS | 36.1 FPS | 54.5 FPS | **54.6 FPS (+101%!)** *(peak **56.5**)* | 28.6 FPS | 57.9 FPS | **58.5 FPS (+105%!)** *(R3: **59.8 FPS**!)* |
| **"Immortal Horde" stress test** *(20+ zombies, 0 kills during 3.5s continuous fire)* | — | — | 54.3 FPS | **53.9 FPS** *(100% RSX-bound; CPU+SPE 59.1)* | — | 56.1 FPS | **57.6 FPS (+1.5 FPS vs. v23!)** |

Averages of four runs each in round 20 with **version 24 (`bo3zmt45s`, 119 parts, 8,653 patched words)**. Even at **stock clocks (500/650 MHz)**, version 24 doubles the continuous-fire frame rate to **54.6 FPS (+101%)** and locks the calm horde scene to **59.9–60.0 FPS**. Overclocked (700/850 MHz), continuous fire averages **58.5 FPS** (round 3 hit **59.8 FPS**), and in the new "Immortal Horde" stress test (20+ zombies locked at 32,767 HP so none die during 3.5 seconds of nonstop minigun fire), the new `pm_kn` SPE job-queue kernel lifts frame rate by **+1.5 FPS** to **57.6 FPS**.

**Stability & 31-minute soak test (Version 24):** 30.8 minutes continuous play across 46 rounds (12 weapons, grenades, reload, pause & movement): **60.0 / 59.9 FPS** at 700/850 MHz and **56.6 / 57.5 FPS** at 500/650 MHz stock, free memory rock-steady at **500 KB** (+320 KB vs v22 thanks to compact layout `hi=d77300`, zero leaks), zero hangs, zero visual glitches. Death → lobby → new match and 2× cold restarts all passed (`v20check` + `v24check` 0 errors across 121,179 frames). New in version 24: `pm_kn` (custom SPE job-queue kernel that stops 214×/frame spin-requeuing of blocked `r_model_skin` jobs, cuts job take from 26 → 9 DMA transfers, prefetches the next SPE binary, and polls quietly — cutting `SPE_starve` from `30.3% → 17.8%` and Main Thread scene time by `-1.16` to `-1.47 ms`).

**Round 20, up to 21 zombies at the same time (earlier Version 19 baseline)**

GPU/VRAM clocks: "stock" is 500/650 MHz, "overclocked" is 700/850 MHz.

| Situation | Original, stock | Patch (v19), stock | Original, overclocked | Patch (v19), overclocked |
|---|---|---|---|---|
| Standing | 32.1 FPS | **41.9 FPS** | 35.1 FPS | **48.6 FPS** |
| Shooting | 34.5 FPS | **42.8 FPS** | 33.8 FPS | **46.3 FPS** |
| Walking | 32.3 FPS | **43.1 FPS** | 34.5 FPS | **48.0 FPS** |
| Looking around | 39.3 FPS | **50.1 FPS** | 37.9 FPS | **52.5 FPS** |
| **Average** | 34.3 FPS | **44.3 FPS (+29%)** | 35.3 FPS | **48.7 FPS (+38%)** |

**When zombies are hit (Version 18, 60 FPS cap lifted)**

| One zombie under fire | Original, stock | Patch (v18), stock | Original, overclocked | Patch (v18), overclocked |
|---|---|---|---|---|
| Open spot on the map | 48 FPS | **54 FPS** | 48 FPS | **67 FPS** |
| Demanding spot on the map | 39 FPS | **41 FPS** | 43 FPS | **54 FPS** |

**Image quality:** Still frames with and without the patch were compared pixel by pixel, including a full horde of zombies right in front of the camera. Differences are invisible to the eye; resolution, textures, and effects remain intact.

### What is changed?

- Only one file: the `EBOOT.BIN` of Zombies mode. Version 24 integrates **119 audited optimization parts** (**8,653 patched words** plus custom PPU and SPE code).
- Maps, textures, models, and sounds are untouched.
- No plugin is needed to play. An SPRX exists only as a development measurement tool.
- This repository contains **no game files** and no compiled `EBOOT.BIN`/`.pkg` binaries. The finished patcher is meant to modify the EBOOT of your own copy.

### Requirements

- *Black Ops III* BLES02166 with update 1.07
- **A PS3 running DEX/PEX CFW, mandatory.** Tested on firmware 4.93 PEX.
- **HEN is not supported yet** (planned right after the late-January break — technically quick to add).
- Overclocking is not required.

### Where does the file go on the PS3?

The patched `EBOOT.BIN` replaces this file:

```
/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN
```

Back up or rename the original first. The game then boots straight into Zombies mode. For multiplayer, put the original back in place.

Please play offline only. The patch has only been tested offline, and going online with a modified EBOOT can get you banned.

### Still to do (after the late-January break)

- **HEN support**
- **Standalone user patcher** that anyone can apply to their own copy
- Optional sharpness & color enhancements (3D Color-Cube LUT / `CCU` shader)
- RSX Depth Bounds Test / Sprite-Meshes for extra stock 500/650 fire headroom
- Split-screen and additional DLC map testing
- **Multiplayer**

### Technical notes

- BO3 already requests all six SPEs by itself, so unlocking more SPEs gains nothing.
- The final **version 24** sources, measurements, recipes, and plan (mostly German) are in [dev](dev), start with [GEMINI.md](GEMINI.md). It cannot be built without your own copy of the game.
- The original plan (German) is in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). It was written before any measurements and is outdated in some places.
