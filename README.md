# TEE-BO3-PS3-60FPS

Performance-Patch für *Call of Duty: Black Ops III* auf der PlayStation 3 (BLES02166, Update 1.07).

**[English version below](#english)**

> **In Entwicklung, noch kein Download.** Der Patch betrifft aktuell **nur den Zombies-Modus** und braucht zwingend eine **PS3 mit DEX-Firmware**.

## Ergebnisse

Gemessen auf einer echten PS3, offline, Karte Shadows of Evil, Bildausgabe 1080p. Das Spiel selbst begrenzt sich auf 60 FPS.

### Runde 20, bis zu 21 Zombies gleichzeitig, immer dieselbe Stelle

| Situation | Takt GPU/VRAM | Original | mit Patch (Version 16) |
|---|---|---|---|
| Stehen | 700/850 MHz (übertaktet) | 34,8 FPS | **45,2 FPS** |
| Schießen | 700/850 MHz | noch offen | **45,8 FPS** |
| Laufen | 700/850 MHz | noch offen | **45,3 FPS** |
| Umsehen | 700/850 MHz | noch offen | **51,5 FPS** |
| Stehen | 500/650 MHz (normal) | 30,8 FPS | noch offen |

„Noch offen“ heißt: mit dieser Fassung noch nicht gemessen. Übertakten allein bringt hier rund 4 FPS, der Patch bei gleichem Takt rund 10 FPS.

### Echte Partie, erste Runden, 700/850 MHz

Mit Patch im Schnitt **55 FPS**: 60 FPS in ruhigen Szenen, etwa 48 bis 50 FPS mit vielen Zombies im Bild.

### Bildqualität

Standbilder mit und ohne Patch wurden Pixel für Pixel verglichen (ohne Zombies im Bild): kein sichtbarer Unterschied. Auflösung, Texturen und Effekte bleiben, wie sie sind.

## Was wird verändert?

- Nur eine Datei: die `EBOOT.BIN` des Zombies-Modus. Darin sind 551 Stellen geändert, dazu kommen knapp 18 KB eigener Code.
- Karten, Texturen, Modelle und Sounds bleiben unverändert.
- Zum Spielen ist kein Plugin nötig. Ein eigenes SPRX gibt es nur als Messwerkzeug für die Entwicklung.
- In diesem Repo liegen keine Spieldateien. Der fertige Patcher soll die EBOOT aus dem eigenen Spiel umbauen.

Woher der Gewinn kommt:

- Zombies und andere Figuren werden auf dem Grafikchip mit deutlich weniger Rechenschritten gezeichnet.
- Der Hauptthread der CPU arbeitet weiter, statt auf andere Prozessoren zu warten.
- Verdeckte Bildteile werden früher aussortiert.
- Die Bewegung des Spielers wird nicht mehr mehrfach neu berechnet, wenn das Ergebnis schon feststeht.
- Licht- und Sichtberechnungen laufen für vier Werte gleichzeitig.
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

- Messung mit normalem Takt, andere Zombies-Karten, Splitscreen und lange Partien
- 60 FPS auch in hohen Runden
- Patcher, den jeder auf sein eigenes Spiel anwenden kann
- HEN-Unterstützung
- Multiplayer

## Technik

- BO3 fordert von sich aus schon alle sechs SPEs an. Mehr SPEs freizuschalten bringt also nichts. Die Bremse ist der Hauptthread der CPU (PPE), bei normalem Takt zusätzlich der Grafikchip.
- Die ursprüngliche Planung steht in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). Sie entstand vor den Messungen und ist an einigen Stellen überholt.

---

## English

Performance patch for *Call of Duty: Black Ops III* on PlayStation 3 (BLES02166, update 1.07).

> **Work in progress, no download yet.** The patch currently affects **Zombies mode only** and strictly requires a **PS3 running DEX firmware**.

### Results

Measured on a real PS3, offline, map Shadows of Evil, 1080p video output. The game itself is capped at 60 FPS.

**Round 20, up to 21 zombies at the same time, always the same spot**

| Situation | GPU/VRAM clock | Original | With patch (version 16) |
|---|---|---|---|
| Standing | 700/850 MHz (overclocked) | 34.8 FPS | **45.2 FPS** |
| Shooting | 700/850 MHz | to be measured | **45.8 FPS** |
| Walking | 700/850 MHz | to be measured | **45.3 FPS** |
| Looking around | 700/850 MHz | to be measured | **51.5 FPS** |
| Standing | 500/650 MHz (stock) | 30.8 FPS | to be measured |

Overclocking alone gains about 4 FPS here, the patch about 10 FPS at the same clock.

**Real match, first rounds, 700/850 MHz:** 55 FPS on average with the patch, 60 FPS in calm scenes, about 48 to 50 FPS with many zombies on screen.

**Image quality:** still frames with and without the patch were compared pixel by pixel (without zombies in view): no visible difference. Resolution, textures and effects stay as they are.

### What is changed?

- Only one file: the `EBOOT.BIN` of Zombies mode. 551 places are changed and just under 18 KB of own code is added.
- Maps, textures, models and sounds are untouched.
- No plugin is needed to play. There is an SPRX, but only as a measuring tool for development.
- This repository contains no game files. The finished patcher is meant to modify the EBOOT of your own copy.

Where the gain comes from:

- Zombies and other characters take far fewer steps to draw on the graphics chip.
- The CPU's main thread keeps working instead of waiting for other processors.
- Hidden parts of the picture are rejected earlier.
- Player movement is no longer calculated several times when the result is already known.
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

- Measurements at stock clocks, other Zombies maps, split screen and long sessions
- 60 FPS in high rounds as well
- A patcher that anyone can apply to their own game
- HEN support
- Multiplayer

### Technical notes

- BO3 already requests all six SPEs by itself, so unlocking more SPEs gains nothing. The bottleneck is the CPU's main thread (PPE), plus the graphics chip at stock clocks.
- The original plan (German) is in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). It was written before any measurements and is outdated in some places.
