# TEE-BO3-PS3-60FPS

Performance-Patch für *Call of Duty: Black Ops III* auf der PlayStation 3 (BLES02166, Update 1.07).

**[English version below](#english)**

> **In Entwicklung, noch kein Download.** Der Patch betrifft aktuell **nur den Zombies-Modus** und braucht zwingend eine **PS3 mit DEX-Firmware**.

## Ergebnisse

Gemessen auf einer echten PS3, offline, Karte Shadows of Evil, Bildausgabe 1080p. Das Spiel selbst begrenzt sich auf 60 FPS.

### Runde 20, bis zu 21 Zombies gleichzeitig, immer derselbe Ablauf

Takt GPU/VRAM: „normal“ ist 500/650 MHz, „übertaktet“ ist 700/850 MHz.

| Situation | Original, normal | Patch, normal | Original, übertaktet | Patch, übertaktet |
|---|---|---|---|---|
| Stehen | 32,1 FPS | **41,9 FPS** | 35,1 FPS | **48,6 FPS** |
| Schießen | 34,5 FPS | **42,8 FPS** | 33,8 FPS | **46,3 FPS** |
| Laufen | 32,3 FPS | **43,1 FPS** | 34,5 FPS | **48,0 FPS** |
| Umsehen | 39,3 FPS | **50,1 FPS** | 37,9 FPS | **52,5 FPS** |
| **Durchschnitt** | 34,3 FPS | **44,3 FPS (+29 %)** | 35,3 FPS | **48,7 FPS (+38 %)** |

Mittelwerte aus je vier Durchgängen mit Version 19. „Schießen“ sind hier einzelne Schüsse, das Dauerfeuer steht in der nächsten Tabelle. Der Patch bringt bei normalem Takt rund 10 FPS und übertaktet rund 13 FPS. Übertakten allein bringt nur rund 1 FPS. Von Match zu Match schwankt der Durchschnitt um etwa 1 FPS: Version 18 kam übertaktet auf 49,7 FPS, im direkten Vergleich im selben Match sind Version 18 und 19 dort gleich schnell.

### Härteste Szene: Minigun in die volle Horde (Version 21)

| Situation | Original, normal | Version 19, normal | Version 20, normal | **Version 21, normal** | Original, übertaktet | Version 20, übertaktet | **Version 21, übertaktet** |
|---|---|---|---|---|---|---|---|
| Volle Horde im Bild, ohne Schuss | 32,4 FPS | 43,2 FPS | 58,2 FPS | **59,9 FPS (+85 %, 60-FPS-Cap!)** | 38,8 FPS | 60,0 FPS | **59,9 FPS (+54 %, 60-FPS-Cap)** |
| Dauerfeuer mit der Minigun („Todbringer“) | 27,1 FPS | 36,1 FPS | 53,1–54,5 FPS | **53,3 FPS (+97 %)** *(Dauerlauf 57,3)* | 28,6 FPS | 54,4–55,2 FPS | **56,4 FPS (+97 %)** *(Spitze 58,6)* |

Mittelwerte aus vier Durchgängen in Runde 20 mit Version 21 (`bo3zmt42s`, 110 Teile, 7.974 geänderte Worte). Version 21 erreicht bei **Standardtakt (500/650 MHz)** mit voller Horde erstmals gelockte **59,9 FPS** (dank eigener Dreieckslisten `ilists` mit automatischer RSX-Umschaltung) und steigert das Minigun-Dauerfeuer bei 700/850 MHz auf **56,4 FPS** (Spitze **58,6 FPS**).

### Stabilität & Dauerlauf (Version 21)

- **42-Minuten-Dauerlauf** (62 Runden mit 12 Waffen, Granaten, Nachladen, Pause & Bewegung):
  - 20,8 min bei 700/850 MHz (31 Runden): **59,9 FPS** (Feuer+Laufen), **59,9 FPS** (Umsehen)
  - 20,8 min bei 500/650 MHz Standardtakt (31 Runden): **57,3 FPS** (Feuer+Laufen), **57,8 FPS** (Umsehen) — **+1,8 / +1,4 FPS** über Version 20 im realen Spielbetrieb
  - Freier Spielspeicher durchgehend konstant bei **180 KB** (kein Speicherleck), 0 Hänger, 0 Grafikfehler.
- **Weitere Prüfungen bestanden:** Tod → Game Over → Lobby → neues Match, 2× Kaltneustart, `v20check` nach 51 min Spielzeit fehlerfrei.
- **Wichtige Neuerungen & Fixes in Version 21:**
  - **Eigene Dreieckslisten (`ilists` / `models/v2`)** dauerhaft vom Kartenstart-Hänger befreit (33-Wort Flush-vor-Shaderpatch-Reihenfolge in `r_draw_lit_static_model`, `r_draw_lit_bsp` und `r_draw_lit`) und mit präziser RSX-Selbstumschaltung (`late_end` vor `0x3cdf9c` VSync-Wait + 4-Bilder-Entprellung) versehen.
  - **Weitere geprüfte CPU-/SPE-/GPU-Optimierungen:** `rays` (`map + pbox`), `shcopy` (128-Byte-Kopierschleife in `r_shaderpatch_ps3`), `r_add_bsp` + `r_add_bsp_sun` (SPE-Bündelung), `near` (Nah-zu-Fern-Figurensortierung für ZCULL), `np2` & `pdat`.

### Wenn Zombies getroffen werden

Jeder Treffer löst Effekte, Treffertests, Skripte und Statistik auf einmal aus. Deshalb fallen die FPS, sobald ein Schuss trifft, schon bei einem einzelnen Zombie. Der größte Einzelposten sind die Blut- und Einschlageffekte, beim Dauerfeuer kommt die Anzeige von Punkten und Munition dazu.

| Ein Zombie unter Beschuss | Original, normal | Patch, normal | Original, übertaktet | Patch, übertaktet |
|---|---|---|---|---|
| Freie Stelle der Karte | 48 FPS | **54 FPS** | 48 FPS | **67 FPS** |
| Aufwendige Stelle der Karte | 39 FPS | **41 FPS** | 43 FPS | **54 FPS** |

Gemessen mit Version 18, die 60-FPS-Grenze des Spiels war dafür aufgehoben.

### Echte Partie, erste Runden, 700/850 MHz

Mit Patch (Version 16) im Schnitt **55 FPS**: 60 FPS in ruhigen Szenen, etwa 48 bis 50 FPS mit vielen Zombies im Bild.

### Bildqualität

Standbilder mit und ohne Patch wurden Pixel für Pixel verglichen, auch mit einer vollen Zombie-Horde direkt vor der Kamera. Unterschiede gibt es nur an einzelnen Bildpunkten. Mit bloßem Auge sind sie nicht zu sehen, und zwischen zwei Bildern des Originals sind sie ähnlich groß. Auflösung, Texturen und Effekte bleiben, wie sie sind. Seit Version 19 werden außerdem die Zeichenprogramme der Effekte gekürzt. In eingefrorenen Szenen unterscheiden sich dadurch 100 bis 1.200 der 691.200 Bildpunkte, rund neun von zehn davon um höchstens zwei von 255 Farbstufen und keiner um mehr als elf. Zwischen zwei Bildern ohne diese Änderung sind es ähnlich viele.

## Was wird verändert?

- Nur eine Datei: die `EBOOT.BIN` des Zombies-Modus. In Version 21 sind 110 geprüfte Optimierungsteile eingebaut (7.974 geänderte Stellen plus eigener PPU-/SPE-Code).
- Karten, Texturen, Modelle und Sounds bleiben unverändert.
- Zum Spielen ist kein Plugin nötig. Ein eigenes SPRX gibt es nur als Messwerkzeug für die Entwicklung.
- In diesem Repo liegen keine Spieldateien. Der fertige Patcher soll die EBOOT aus dem eigenen Spiel umbauen.

Woher der Gewinn kommt:

- Zombies und andere Figuren werden auf dem Grafikchip mit deutlich weniger Rechenschritten gezeichnet, zusätzlich werden 195 Eckpunktprogramme neu geordnet und verkürzt.
- Die Zeichenprogramme von Blut, Rauch, Feuer und Regen werden kurz vor dem Zeichnen auf einer SPE um überflüssige Rechenschritte gekürzt; transparente Ränder von Effekt-Sprites werden beschnitten und unnötige Tiefenkopien eingespart.
- Verdeckte bewegliche Modelle, leere Lampen- und Schattengeometrie sowie nicht sichtbare Bereiche werden vorab aussortiert.
- SPE-Programme (`entity_offload_spu`, `fx_update_portalled`, `nuge_physics`, `r_draw_lit`, `r_dpvs_*`) nutzen Zeilencaches und Bündelung statt zehntausender kleiner XDR-DMA-Einzelzugriffe.
- Der Grafikchip bearbeitet weniger Bildpunkte gleichzeitig und muss Texturen dadurch seltener mehrfach laden.
- Der Hauptthread der CPU arbeitet weiter, statt auf andere Prozessoren zu warten; Warteschleifen und SPE-Auftragskerne blockieren sich nicht mehr gegenseitig.
- Die Bewegung des Spielers wird nicht mehr mehrfach neu berechnet, wenn das Ergebnis schon feststeht.
- Bei Treffern wird die Spielstatistik nicht mehr Stelle für Stelle abgesucht; Licht-, Sicht- und Kollisionsrechnungen laufen gebündelt.
- Oft gebrauchte Daten werden rechtzeitig in den schnellen Zwischenspeicher geholt.

## Voraussetzungen

- *Black Ops III* BLES02166 mit Update 1.07
- **PS3 mit DEX-Firmware, zwingend.** Die aktuelle EBOOT ist für DEX-Konsolen gedacht. Getestet ist sie nur auf Firmware 4.93 PEX.
- **HEN wird noch nicht unterstützt.** Das kommt mit der finalen Version.
- Übertakten ist nicht nötig.

## Wohin kommt die Datei auf der PS3?

Die gepatchte `EBOOT.BIN` ersetzt diese Datei:

```
/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN
```

Vorher das Original sichern oder umbenennen. Das Spiel startet damit direkt in den Zombies-Modus. Für den Multiplayer kommt das Original wieder an seinen Platz.

Bitte nur offline spielen. Der Patch ist nur offline getestet, und online kann eine veränderte EBOOT zum Bann führen.

## Was noch fehlt

- Weitere SPE-Optimierungen (`r_add_staticmodel`/`sun`, `fx_add_mark`/`fx_draw`)
- Messungen im Splitscreen und auf weiteren DLC-Karten
- Patcher, den jeder auf sein eigenes Spiel anwenden kann
- HEN-Unterstützung
- Multiplayer

## Technik

- BO3 fordert von sich aus schon alle sechs SPEs an. Mehr SPEs freizuschalten bringt also nichts.
- Der finale Stand von Version 21 (Quellcode, Messwerte, Rezepte, Plan) liegt in [dev](dev), der Einstieg ist [GEMINI.md](GEMINI.md). Ohne das eigene Spiel lässt er sich nicht bauen.
- Die ursprüngliche Planung steht in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). Sie entstand vor den Messungen und ist an einigen Stellen überholt.

---

## English

Performance patch for *Call of Duty: Black Ops III* on PlayStation 3 (BLES02166, update 1.07).

> **Work in progress, no download yet.** The patch currently affects **Zombies mode only** and strictly requires a **PS3 running DEX firmware**.

### Results

Measured on a real PS3, offline, map Shadows of Evil, 1080p video output. The game itself is capped at 60 FPS.

**Round 20, up to 21 zombies at the same time, always the same routine**

GPU/VRAM clocks: "stock" is 500/650 MHz, "overclocked" is 700/850 MHz.

| Situation | Original, stock | Patch, stock | Original, overclocked | Patch, overclocked |
|---|---|---|---|---|
| Standing | 32.1 FPS | **41.9 FPS** | 35.1 FPS | **48.6 FPS** |
| Shooting | 34.5 FPS | **42.8 FPS** | 33.8 FPS | **46.3 FPS** |
| Walking | 32.3 FPS | **43.1 FPS** | 34.5 FPS | **48.0 FPS** |
| Looking around | 39.3 FPS | **50.1 FPS** | 37.9 FPS | **52.5 FPS** |
| **Average** | 34.3 FPS | **44.3 FPS (+29%)** | 35.3 FPS | **48.7 FPS (+38%)** |

Averages of four runs each with version 19. "Shooting" means single shots here, constant fire is in the next table. The patch gains about 10 FPS at stock clocks and about 13 FPS overclocked. Overclocking alone gains only about 1 FPS. The average moves by about 1 FPS from match to match: version 18 reached 49.7 FPS overclocked, but switched directly within the same match, versions 18 and 19 are equally fast there.

**Hardest scene: minigun into the full horde (Version 21)**

| Situation | Original, stock | Version 19, stock | Version 20, stock | **Version 21, stock** | Original, overclocked | Version 20, overclocked | **Version 21, overclocked** |
|---|---|---|---|---|---|---|---|
| Full horde on screen, not shooting | 32.4 FPS | 43.2 FPS | 58.2 FPS | **59.9 FPS (+85%, 60 FPS cap!)** | 38.8 FPS | 60.0 FPS | **59.9 FPS (+54%, 60 FPS cap)** |
| Continuous minigun fire ("Death Machine") | 27.1 FPS | 36.1 FPS | 53.1–54.5 FPS | **53.3 FPS (+97%)** *(soak 57.3)* | 28.6 FPS | 54.4–55.2 FPS | **56.4 FPS (+97%)** *(peak 58.6)* |

Averages of four runs each in round 20 with version 21 (`bo3zmt42s`, 110 parts, 7,974 patched words). At stock clocks (500/650 MHz), version 21 hits a locked **59.9 FPS** with the full horde on screen (via custom triangle index lists `ilists` with automatic RSX headroom switching) and raises overclocked continuous minigun fire to **56.4 FPS** (peak **58.6 FPS**).

**Stability & 42-minute soak test (Version 21):** 41.6 minutes continuous play across 62 rounds (12 weapons, grenades, reload, pause & movement): **59.9 / 59.9 FPS** at 700/850 MHz and **57.3 / 57.8 FPS** at 500/650 MHz stock (+1.8 / +1.4 FPS over version 20 in real gameplay), free memory rock-steady at **180 KB** (zero leaks), zero hangs, zero visual glitches. Death → lobby → new match and 2× cold restarts all passed (`v20check` 0 errors). Fixed the `ilists` map-start hang (33-word flush-before-shaderpatch ordering in SM/BSP/LIT) and `late_end` RSX self-switching (`0x3cdf9c` entry + 4-frame debounce), and integrated `rays` (`map + pbox`), `shcopy`, `r_add_bsp`/`r_add_bsp_sun`, `near` (ZCULL sorting), `np2`, and `pdat`.

**When zombies are hit**

Every hit triggers effects, hit tests, scripts and statistics at once. That is why the frame rate drops the moment a shot connects, even with a single zombie. The largest single part are the blood and impact effects. Under continuous fire, the points and ammo display adds to it.

| One zombie under fire | Original, stock | Patch, stock | Original, overclocked | Patch, overclocked |
|---|---|---|---|---|
| Open spot on the map | 48 FPS | **54 FPS** | 48 FPS | **67 FPS** |
| Demanding spot on the map | 39 FPS | **41 FPS** | 43 FPS | **54 FPS** |

Measured with version 18, with the 60 FPS cap of the game lifted.

**Real match, first rounds, 700/850 MHz:** 55 FPS on average with the patch (version 16), 60 FPS in calm scenes, about 48 to 50 FPS with many zombies on screen.

**Image quality:** still frames with and without the patch were compared pixel by pixel, including a full horde of zombies right in front of the camera. Only single pixels differ. The differences are invisible to the eye and similar in size to those between two frames of the original. Resolution, textures and effects stay as they are. Since version 19 the drawing programs of the effects are shortened as well. In frozen scenes, 100 to 1,200 of the 691,200 pixels differ because of that, about nine out of ten of them by no more than two of 255 colour steps and none by more than eleven. Between two frames without this change the number is similar.

### What is changed?

- Only one file: the `EBOOT.BIN` of Zombies mode. 590 places are changed and about 28 KB of own code is added.
- Maps, textures, models and sounds are untouched.
- No plugin is needed to play. There is an SPRX, but only as a measuring tool for development.
- This repository contains no game files. The finished patcher is meant to modify the EBOOT of your own copy.

Where the gain comes from:

- Zombies and other characters take far fewer steps to draw on the graphics chip.
- The drawing programs for blood, smoke, fire and rain are stripped of needless steps by an SPE right before drawing.
- The graphics chip works on fewer pixels at the same time, so it has to reload textures less often.
- The CPU's main thread keeps working instead of waiting for other processors.
- Threads that have to wait no longer sleep longer than needed and no longer lose their priority.
- Hidden parts of the picture are rejected earlier.
- Player movement is no longer calculated several times when the result is already known.
- When hits land, the match statistics are no longer searched entry by entry.
- Lighting and visibility calculations handle four values at once.
- Frequently used data is fetched into the fast cache in time.

### Requirements

- *Black Ops III* BLES02166 with update 1.07
- **A PS3 running DEX firmware, mandatory.** The current EBOOT is meant for DEX consoles. It has only been tested on firmware 4.93 PEX.
- **HEN is not supported yet.** Support will come with the final version.
- Overclocking is not required.

### Where does the file go on the PS3?

The patched `EBOOT.BIN` replaces this file:

```
/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN
```

Back up or rename the original first. The game then boots straight into Zombies mode. For multiplayer, put the original back in place.

Please play offline only. The patch has only been tested offline, and going online with a modified EBOOT can get you banned.

### Still to do

- Additional SPE optimizations (`r_add_staticmodel`/`sun`, `fx_add_mark`/`fx_draw`)
- Split-screen and additional DLC map testing
- A patcher that anyone can apply to their own game
- HEN support
- Multiplayer

### Technical notes

- BO3 already requests all six SPEs by itself, so unlocking more SPEs gains nothing.
- The final version 21 sources, measurements, recipes and plan (mostly German) are in [dev](dev), start with [GEMINI.md](GEMINI.md). It cannot be built without your own copy of the game.
- The original plan (German) is in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). It was written before any measurements and is outdated in some places.
