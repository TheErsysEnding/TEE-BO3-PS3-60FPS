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
| Stehen | 32,1 FPS | **41,6 FPS** | 35,1 FPS | **49,6 FPS** |
| Schießen | 34,5 FPS | **40,7 FPS** | 33,8 FPS | **47,7 FPS** |
| Laufen | 32,3 FPS | **41,2 FPS** | 34,5 FPS | **48,8 FPS** |
| Umsehen | 39,3 FPS | **49,9 FPS** | 37,9 FPS | **53,0 FPS** |
| **Durchschnitt** | 34,3 FPS | **43,0 FPS (+25 %)** | 35,3 FPS | **49,7 FPS (+41 %)** |

Mittelwerte aus je vier Durchgängen mit Version 18. Der Patch bringt bei normalem Takt rund 9 FPS und übertaktet rund 14 FPS. Übertakten allein bringt nur rund 1 FPS.

### Härteste Szene: Minigun in die volle Horde, 700/850 MHz

| Situation | Original | Patch |
|---|---|---|
| Volle Horde im Bild, ohne Schuss | 37,2 FPS | **50,8 FPS** |
| Dauerfeuer mit der Minigun („Todbringer“) in die Horde | 30,4 FPS | **37,3 FPS** |

Hier ist der Prozessor die Grenze und der Grafikchip wartet auf ihn. Noch mehr GPU-Takt hilft in dieser Szene deshalb nicht. (Gemessen mit Version 17. Die neuen Teile von Version 18 machen in dieser Szene keinen messbaren Unterschied.)

### Wenn Zombies getroffen werden

Jeder Treffer löst Effekte, Treffertests, Skripte und Statistik auf einmal aus. Deshalb fallen die FPS, sobald ein Schuss trifft, schon bei einem einzelnen Zombie. Bei 700/850 MHz kostete das mit Version 17 noch 1,2 ms je Bild, mit Version 18 sind es 0,9 ms. Während der Treffer sind das 62 statt 61 FPS (für die Messung war die 60-FPS-Grenze des Spiels aufgehoben). Bei 500/650 MHz ist dieser Gewinn noch nicht belegt, dort widersprachen sich die Messungen. Der Rest verteilt sich auf sehr viele kleine Rechenschritte.

### Echte Partie, erste Runden, 700/850 MHz

Mit Patch (Version 16) im Schnitt **55 FPS**: 60 FPS in ruhigen Szenen, etwa 48 bis 50 FPS mit vielen Zombies im Bild.

### Bildqualität

Standbilder mit und ohne Patch wurden Pixel für Pixel verglichen, auch mit einer vollen Zombie-Horde direkt vor der Kamera. Unterschiede gibt es nur an einzelnen Bildpunkten. Mit bloßem Auge sind sie nicht zu sehen, und zwischen zwei Bildern des Originals sind sie ähnlich groß. Auflösung, Texturen und Effekte bleiben, wie sie sind. Verglichen wurde Version 17, am Zeichnen hat sich seitdem nichts geändert.

## Was wird verändert?

- Nur eine Datei: die `EBOOT.BIN` des Zombies-Modus. Darin sind 562 Stellen geändert, dazu kommen knapp 20 KB eigener Code.
- Karten, Texturen, Modelle und Sounds bleiben unverändert.
- Zum Spielen ist kein Plugin nötig. Ein eigenes SPRX gibt es nur als Messwerkzeug für die Entwicklung.
- In diesem Repo liegen keine Spieldateien. Der fertige Patcher soll die EBOOT aus dem eigenen Spiel umbauen.

Woher der Gewinn kommt:

- Zombies und andere Figuren werden auf dem Grafikchip mit deutlich weniger Rechenschritten gezeichnet.
- Der Hauptthread der CPU arbeitet weiter, statt auf andere Prozessoren zu warten.
- Programmteile, die auf andere warten, schlafen nicht mehr länger als nötig und verlieren dabei nicht mehr ihren Vorrang.
- Verdeckte Bildteile werden früher aussortiert.
- Die Bewegung des Spielers wird nicht mehr mehrfach neu berechnet, wenn das Ergebnis schon feststeht.
- Bei Treffern wird die Spielstatistik nicht mehr Stelle für Stelle abgesucht.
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

- Dauertest: Eine Entwicklungsfassung von Version 18 ist einmal kurz nach dem Matchbeginn hängen geblieben, die Ursache ist noch offen
- Messungen auf anderen Zombies-Karten, im Splitscreen und in langen Partien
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

**Round 20, up to 21 zombies at the same time, always the same routine**

GPU/VRAM clocks: "stock" is 500/650 MHz, "overclocked" is 700/850 MHz.

| Situation | Original, stock | Patch, stock | Original, overclocked | Patch, overclocked |
|---|---|---|---|---|
| Standing | 32.1 FPS | **41.6 FPS** | 35.1 FPS | **49.6 FPS** |
| Shooting | 34.5 FPS | **40.7 FPS** | 33.8 FPS | **47.7 FPS** |
| Walking | 32.3 FPS | **41.2 FPS** | 34.5 FPS | **48.8 FPS** |
| Looking around | 39.3 FPS | **49.9 FPS** | 37.9 FPS | **53.0 FPS** |
| **Average** | 34.3 FPS | **43.0 FPS (+25%)** | 35.3 FPS | **49.7 FPS (+41%)** |

Averages of four runs each with version 18. The patch gains about 9 FPS at stock clocks and about 14 FPS overclocked. Overclocking alone gains only about 1 FPS.

**Hardest scene: minigun into the full horde, 700/850 MHz**

| Situation | Original | Patch |
|---|---|---|
| Full horde on screen, not shooting | 37.2 FPS | **50.8 FPS** |
| Continuous minigun fire ("Death Machine") into the horde | 30.4 FPS | **37.3 FPS** |

Here the CPU is the limit and the graphics chip waits for it, so raising the GPU clock even further does not help in this scene. (Measured with version 17. The parts added in version 18 make no measurable difference in this scene.)

**When zombies are hit:** every hit triggers effects, hit tests, scripts and statistics at once. That is why the frame rate drops the moment a shot connects, even with a single zombie. At 700/850 MHz this cost 1.2 ms per frame with version 17 and costs 0.9 ms with version 18. While hits land, that is 62 instead of 61 FPS (the 60 FPS cap was lifted for this measurement). This gain is not confirmed at 500/650 MHz yet, where the measurements contradicted each other. The rest is spread over a very large number of small calculations.

**Real match, first rounds, 700/850 MHz:** 55 FPS on average with the patch (version 16), 60 FPS in calm scenes, about 48 to 50 FPS with many zombies on screen.

**Image quality:** still frames with and without the patch were compared pixel by pixel, including a full horde of zombies right in front of the camera. Only single pixels differ. The differences are invisible to the eye and similar in size to those between two frames of the original. Resolution, textures and effects stay as they are. Version 17 was used for the comparison, and nothing about the drawing has changed since.

### What is changed?

- Only one file: the `EBOOT.BIN` of Zombies mode. 562 places are changed and just under 20 KB of own code is added.
- Maps, textures, models and sounds are untouched.
- No plugin is needed to play. There is an SPRX, but only as a measuring tool for development.
- This repository contains no game files. The finished patcher is meant to modify the EBOOT of your own copy.

Where the gain comes from:

- Zombies and other characters take far fewer steps to draw on the graphics chip.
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

- Stability testing: a development build of version 18 froze once shortly after a match started, the cause is still open
- Measurements on other Zombies maps, in split screen and in long sessions
- 60 FPS in high rounds as well
- A patcher that anyone can apply to their own game
- HEN support
- Multiplayer

### Technical notes

- BO3 already requests all six SPEs by itself, so unlocking more SPEs gains nothing. The bottleneck is the CPU's main thread (PPE), plus the graphics chip at stock clocks.
- The original plan (German) is in [TEE_BO3_PS3_60FPS_PATCHER.md](TEE_BO3_PS3_60FPS_PATCHER.md). It was written before any measurements and is outdated in some places.
