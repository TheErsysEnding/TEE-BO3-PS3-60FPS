# BO3 PS3 (BLES02166, 1.07, Zombies): technische Notizen

Alle Adressen gelten für die Zombies-EBOOT 1.07. Nur Zahlen und eigene Werkzeuge, keine Spieldateien.

## Automatischer Testlauf
- `src/autorun.py start|quit|clock 500|700|hold 500|700|r20 ...` startet und beendet das Spiel, springt in Runde 20, stellt den Takt nur im Spiel um.
- `src/up.py "Ordner in PS3"` lädt eine Fassung hoch (nur im XMB) und liest alles zurück. `src/startcfg.py "scene B H; mode 720"|off` schreibt das Startskript.
- `src/phases.py phasen runden name` misst feste Abschnitte, `src/phtab.py name` gibt je Abschnitt eine Zeile aus, `src/phcmp.py name A B` vergleicht zwei, `src/tree.py name phase thread` zeigt die Kosten geschachtelt, `src/gputab.py name` die Zeit des Grafikchips je Zeichenschritt.
- `src/dvars.py read` liest die Einstellungen des Spiels aus dem laufenden Spiel (Ergebnis `build/dvars.json`), `src/dvarslots.py` findet ihre Speicherplätze.
- `src/make.sh cfg.json name "Ordnertitel"` baut, prüft, signiert und startet eine Fassung am PC im Ersatzlauf.

## Einstellungen (dvars)
- Namen sind gehasht: FNV-1a, Start 0xe5770569, Primzahl 0x1000193, Kleinbuchstaben, danach noch einmal mal Primzahl (`src/scrhash.py`).
- Aufbau: +0 Hash, +4 Flags, +6 Typ (1 ja/nein, 2 Kommazahl, 6 Zahl, 7 Auswahl), +8 Wert. Direkt in +8 schreiben, nie den Konsolenbefehl `set` benutzen (hängt die Konsole auf).
- `sm_sunEnable` und `sm_spotEnable` werden in 0x419998 in jedem Bild neu gesetzt, direktes Schreiben wirkt dort nicht. `sm_maxLights` (Standard 4) wirkt, gelesen in 0x40e300.
- Detailstufen: `r_lodScaleRigid` und `r_lodBiasRigid` gelten für alles (0x4192c8), die Skinned-Varianten liest niemand.

## Skriptvariablen (Runde 20)
- Zeiger auf die Tabelle 0x1103980, 95000 Einträge zu 28 Byte: +0 Wert, +4 Flags (Typ = Bits 19 bis 23, int 7, frei 27), +16 Namens-Hash, +24 Elternteil, +26 nächster.
- `round_number` = 19 und `zombie_total` = 0 ergibt Runde 20 mit 60 Zombies, 21 gleichzeitig.

## Bild
- Größe der 3D-Szene: zwei u16-Paare bei 0xe12f70 und 0xe12f74 (Original 960x720). Ausgabe-Tabelle 0xe0bc98, 20 Byte je Eintrag, Auswahl in 0x4025f0. Puffertabelle 0xe0bff0, angelegt in 0x41308c, abhängige Größen in 0x413a08.
- Zeichenschritte: RB_ExecuteFrame 0x3c7378, 3D-Teil 0x3ce6d0, Ausgabe und 2D 0x3c6b40.
- Zeitstempel des Grafikchips: Berichtsnummern vergibt das Spiel über 0x19874e8 (nächste) und 0x19874ec (Ende 8192), sie liegen im Hauptspeicher (`cellGcmGetReportDataAddressLocation(n, 1)`, Stub 0xa39eb4).

## Server und Zombies
- Objekte 0x17bb2e8, 848 Byte je Objekt, Zombies = Typ 18, Handler 2, Denkfunktion 0x6ae684; Zustandstabelle 0xabac28 (24 Byte je Zustand), Zustand 1 = 0x292778, Zustand 2 = 0x292330.
- Server-Schleife 0x5e7db0 (20 Hz), G_RunFrame 0x328340, Skriptausführung 0x1c20d4, SV_SendClientMessages 0x5ed9bc.

## Jobs und Threads
- Warteschlangen: 0xe467d0 PPE, 0xe46850 SPE vorn, 0xe46810 SPE, 0xe46750 Hauptthread und SPE, 0xe46790 alle vorn, 0xe46890 alle hinten. Arbeitertabelle [0xded9f8], 0xa0 Byte je Arbeiter.
- Prioritäten (kleiner = zuerst): Ton 900, Render 1002, Netz 1003, Haupt 1009, Server 1010, Job-Helfer 1012, Streaming 1013.
- Ton: 0x5f99c4 `li r3,25` = Mindestabstand in ms. Streaming: Aufruf 0x438894.

## Grafikchip im Einzelnen (Runde 20, 960x720, 2026-12-29)
- Zeit je Zeichenschritt bei 500/650 (ms je Bild): Figuren (LIT, Schritt 17) 8,7 bis 11,2; Wände (LIT_BSP) 3,9 bis 4,4; Nachbearbeitung 3,25; Effekte 2 bis 3; feste Modelle 2,6; Sonnenschatten 2,2; Tiefe 1,3; Rest darunter. Zusammen 28 bis 32 ms.
- Fenster nur 8x8 Pixel (`clip1`): Figuren 7,3 bis 8,8 ms, also fast reine Eckpunktarbeit. Mehr Grafiktakt hilft dort kaum (700/850 nur 10 %).
- Ursache: Jedes Figurenprogramm liest die Knochen pro Eckpunkt aus einer Textur (15 TXL, 3 je Knochen, 1024x1 RGBA32F im VRAM, Kommando 0x900). Ersetzt man die TXL durch einfache Kopien, fallen 3,1 von 8,3 ms weg (500/650, Fenster 8x8).
- Alle 61 Figurenprogramme von zm_zod (48 verschiedene) haben denselben Knochenteil, Befehl 0 bis 98, nur Register und Konstantennummern wechseln. Konstanten 0 bis 371 sind im ganzen Bild unbenutzt (124 Knochen zu 3 Zeilen). Modelle haben meist bis 58 Knochen, eines mindestens 142.
- Gewichte (t6, u8) sind immer vollständig (Summe 255), Knochennummern in t7. Zeilen a/b/c = Textur-x (3*i + 0,5 / 1,5 / 2,5)/1024.
- `src/vpdis.py` liest Eckpunktprogramme, `src/vpasm.py` schreibt sie, `src/vpheap.py` sucht alle im Speicherabzug (`src/heapdump.py from size`, Ablage `build/heap`, bleibt lokal), `src/vpopt.py` schreibt den Knochenteil um.
- Befehlsstrom: `src/cmdscan.py take|show`, einzelne Aufrufe `src/cmddraw.py name schritt`. Speicher 0x30000000 = Versatz 0. SPE-Listen 16 KB, Kopf +0 Sprung zum Anfang (Sprung auf sich selbst, solange die SPE rechnet), +20 Rücksprung in den Ring. Listen werden angesprungen, Eckpunktprogramme per CALL geholt (nur eine Ebene erlaubt).
- Wartezeiten des Chips: `src/rsxs.py take|show`. Auf SPE-Listen wartet er nur 0,95 ms je Bild.
- Zeichenjobs: 0x418784 r_add_draw_calls startet 0x4184a8, dort r_draw_depth 0x417e94, r_draw_lit 0x417f80 (Ansicht, Stufe, erster Eintrag, Teile), lit_bsp 0x418138, feste Modelle 0x4182f0.
- Figuren: SPE-Job dobj_skin (Einstieg 0x5338) und sein PPE-Zwilling 0x3e6200 legen 48 Byte je Knochen in den "GPU skinning matrix buffer" (Belegung 0x3e6138), danach r_model_skin.
- SPE-Programme liegen in der EBOOT, Liste mit `src/spemods.py`, herausgezogen in `build/spe/`, Registrierung 0x43e134 über 0x967dec(Datensatz, Name, Art, PPE-Funktion, Programm, Größe).

## Zeiten der Prozessoren (Runde 20, stehend, 700/850, 36,8 FPS)
- Hauptthread 27 ms: Szenenaufbau 0x16dee0 23,7 bis 25,6, darin 0xe48d0 7,7 bis 8,0 (etwa 3,1 Warten), 0xd1e70 -> 0x41d668 etwa 7 (etwa 3,0 Warten), 0x1197c8 2,1, 0x1538a0 1,5, 0x16b87c 1,3, 0x417d00 1,1. Selbst gerechnete Jobs etwa 6,5 ms je Bild.
- Server je Bild: G_RunFrame 18,5 ms, darin Zombies 10,1 (Zustandsfunktion 0x292778 8,0: Verhaltensbaum 0x292650 3,0, 0x6ab780 0,7, 0x6afea4 0,4), Skripte 2,3 bis 2,6, 0x4a5170 1,2 bis 1,6, Animationsnotizen 0x327090 1,5 bis 2,0, 0x2ead28 1,0; SV_SendClientMessages 4,1.
- Job-Helfer: updatesound_worker 6 bis 8 ms, r_stream_update_fileblocks 4 bis 5 ms je Bild. Beide PPE-Threads sind zu 98 % belegt, von sechs SPEs etwa 2,8.
- Ohne Gewinn: 3D-Bild kleiner (640x720), Thread-Prioritäten, Streaming halb so oft, V-Sync aus, Unschärfe/Nebel aus. `lod4` (gröbere Figuren) bringt bei 500/650 33,9 -> 38,1 FPS, bei 700/850 nichts.

## Figuren schneller zeichnen (am 2026-12-29 im laufenden Spiel bewiesen)

Ursache: Die Eckpunktprogramme der Figuren lesen die Knochenmatrizen je Eckpunkt aus einer Textur (bis zu 12 Zugriffe). Neu: Die Matrizen kommen als
Konstanten c[0]... zum Grafikchip, der Knochenteil braucht 16 statt 30 bis 78 Schritte. Das Bild ist gleich (Pausenmenue, `figcheck.py`).

| Takt | Fassung | Bild je Sekunde | Zeit je Bild | 3D auf dem Grafikchip | davon Figuren (LIT) |
|---|---|---|---|---|---|
| 500/650 | Original (f0_500) | 30,8 | 32,5 ms | 31,6 ms | 10,4 ms |
| 500/650 | neu (f1_500, Phase fig) | 35,1 | 28,4 ms | 26,4 ms | 6,5 ms |
| 700/850 | alt (f1_700, base) | 34,4 | 29,2 ms | 26,3 ms | 9,4 ms |
| 700/850 | neu (f1_700, fig) | 34,3 | 29,2 ms | 21,6 ms | 5,4 ms |

Runde 20, 21 Zombies, fester Platz. "base" in f1 = neue Programme mit Texturweg (etwas langsamer als das Original, f0 ist das echte Original).
Danach ist bei beiden Takten der Hauptprozessor die Grenze (28 bis 29 ms).

Teile (alles in `src/`, Ergebnis in `build/spe/new/`):
- `vpopt.py level2` schreibt ein Figurenprogramm in dieselbe Laenge um: Sprungbit 1 gesetzt = Konstanten, sonst Textur (Rueckfall fuer Modelle mit mehr
  als 122 Knochen und fuer alle anderen Zeichenwege). `vpemu.py` rechnet alle 61 Programme gegen das Original nach.
- `spu/mskin.S` (Zusatz zu r_model_skin, liegt in unbenutzten Funktionen ab 0x2200): schreibt die Matrizen zusaetzlich als fertige Befehle in den
  Hauptspeicher, je 128 Byte Matrizen ein Stueck von 144 Byte { RET, 0, 0x00841efc, 8*k } + Daten, am Ende RET. Platz: die letzten 288000 Byte des
  Befehlsspeichers jedes Bildes (Grenze 0x1b7e508 und Kopie 0x2552460: 0x3c0000 -> 0x379b00; benutzt werden nur 0x180000).
- `spu/draw.S` (ersetzt Teile von r_draw_lit 0x156c0/0x15a00 und r_draw_depth 0x10038/0x10378): statt 7 Woerter Textur ein CALL und Nullen, Sprungbits + 2.
- `spu/build.py` baut, `spu/emu.py` prueft mit einem kleinen Interpreter, `figload.py on|use 1|use 0|off` tauscht es im laufenden Spiel.
- Plugin Fassung 11: Befehle `load` (Datei tee_load.bin: Adresse, Laenge, Daten; der Zeichenfaden steht dabei still) und `code addr woerter`
  (Programmcode ueber den Kern der Cobra-Firmware, Aufruf 8 / 0x7777 / 0x32 mit Prozessnummer, Adresse, Puffer, Laenge).
- Eintrag je Eckpunktprogramm im Speicher (16 Byte, z. B. 0x13bac40): Name, Zeiger auf Block - 16, Grafikadresse des Blocks, Groessen. Hier muss die
  spaetere EBOOT-Fassung beim Laden umwandeln.

## Hauptthread entlasten (am 2026-12-29 im laufenden Spiel bewiesen)

Beide Prozessorthreads des PPE sind zu etwa 98 % belegt. Deshalb zaehlt jede gesparte Rechenzeit im Hauptthread und jede Wartezeit, in der er
etwas Sinnvolles tut. Die Teile stehen in `build/agent_main/notes.md` (Beweise am Code) und `src/patch/mainfix.S`:

| Teil | Was | Stellen |
|---|---|---|
| P1 | leere Ton- und Effektplaetze der Figuren sofort ueberspringen | 154938, 9c030, e4644 |
| P2 | Menue und Anzeige waehrend der Wartezeiten der Szene rechnen | 16f42c, 41e880, 41e8cc, 41e8dc, 1e3e04, 1e3e28, 1e3e94 |
| P3 | Vorausberechnung des Spielers, waehrend die SPEs die Figuren rechnen (setjmp/longjmp des Spiels) | 16e7d0, e5970, 16eaf4 |
| P4 | Objekte ohne Animation nicht sperren und wieder freigeben | e5d20 |
| P5 | Wecksignal nur, wenn der Helfer schlaeft | 1917c, 19338 |
| P6 | Tonauftrag gleich an den Helfer | 5f9988 |

Gemessen in Runde 20 mit 21 Zombies, 700/850, neue Figuren an (Logs m1_700 bis m4_700):

| Fassung | Bilder je Sekunde | Zeit je Bild |
|---|---|---|
| ohne | 34,9 bis 35,0 | 28,6 ms |
| P1+P4+P5+P6 | 37,4 | 26,7 ms (-1,8) |
| dazu P2 | 37,2 bis 37,8 | 26,5 bis 26,9 ms (-1,7 bis -2,1) |
| dazu P3 | 39,2 | 25,5 ms (-3,1) |

Schalterwort in der EBOOT-Fassung: 0x2c90e90, ein gesetztes Bit schaltet ab (1 P1, 2 P2, 4 P4, 8 P5, 0x10 P6, 0x20 P3).

### Was nichts gebracht hat
- Hardware-Prioritaet der Threads, Job-Zuteilung an andere Arbeiter (fuenf Varianten), Eckpunktprogramme noch staerker umsortieren (level3).
- Schneiden der Sichtfenster in Vierergruppen (`build/leaf/poly_with_cut.S`), Vorausladen in den Schleifen je Figur (e4f8c, e5254, e3698).
- Kantenglaettung weglassen spart 1,4 ms auf dem Grafikchip, aber die Anzeige leuchtet dann falsch. Zeitstempel des Spiels weglassen: 0,76 ms, nicht uebernommen.
- Sparen beim Spielserver (Zombies seltener schauen, tasten, Wege pruefen lassen; `srvload.py`): 0 bis -0,5 ms, im Rauschen. Weglassen.
- Kleineres 3D-Bild, V-Sync, andere Threadprioritaeten, Ton und Nachladen seltener: kein verlaesslicher Gewinn.

## Dauerhafte Fassung: `src/patch/mkpatch.py`

`mkpatch.py EBOOT.elf neu.elf [Teile]` arbeitet auf der entschluesselten Zombies-EBOOT des eigenen Spiels (Eingabe `input/EBOOT.elf`). Ohne Angabe kommen alle
sechzehn Teile hinein: fig, main, rsx, pred, light, cull, poly, snd, pre, room, scan, prio, poll, lock, stat, fpo. Es bringt keine Spieldateien mit, nur eigenen
Code (`hooks.S`, `mainfix.S`, `vpconv.c`, `src/spe/`), geaenderte Woerter und Pruefzahlen. Jede Stelle wird vorher mit dem erwarteten alten Wort verglichen.

| Stelle | Aenderung |
|---|---|
| 58f934, 40fad0, 40fadc | Grenze des Befehlsspeichers 0x3c0000 -> 0x379b00 |
| 40fe9c | angelegt wird trotzdem die volle Groesse |
| 40fea8 | `hook_mem`: fuellt den Platz fuer die Knochenbefehle mit "zurueck" |
| 1f34c0 | `hook_vp`: jedes geladene Eckpunktprogramm geht durch `vpconv.c` (0 = keine Figur, 1 = umgeschrieben, 2 = unbekannt) |
| bde180, b81e80, bc8280 | die drei SPE-Programme r_model_skin, r_draw_lit, r_draw_depth |
| be8680 + 470, aa0, 5900 | Teil fpo: SPE-Programm r_shaderpatch_ps3 (Prüfsumme wird verglichen), ruft den Kürzer auf. Dessen Code liegt hinter dem eigenen PPE-Code (Version 19: dc8400), die Tabelle hinter den eigenen Daten (2c96100) |

Rueckfall: Findet `vpconv.c` ein Figurenprogramm, das es nicht kennt, setzt es die Grenze auf 0x379a80. Die SPE-Programme vergleichen sie mit 0x379b00 und
nehmen dann wieder die Textur, das Bild bleibt richtig. Zaehler (keine Figur, umgeschrieben, unbekannt, erstes unbekanntes): 0x2c90e40.
Geprueft am PC: `src/patch/testconv.py` laesst den fertigen PS3-Code ueber alle 316 Eckpunktprogramme laufen (61 Figuren), Wort fuer Wort gleich wie Python.

## Version 16: alle neun Teile (2026-12-30)

`build/patch/zm_all6.elf`: 551 geänderte Befehle, 17872 Byte eigener Code ab 0xdc3700, Arbeitsspeicher 0x2c90e40..0x2c96030, keine Daten verändert.

| Teil | Was | Stelle | Gewinn |
|---|---|---|---|
| fig | Figurenprogramme lesen die Knochen als Konstanten | siehe oben | Grafikchip -4 bis -5 ms |
| main | Hauptthread nutzt seine Wartezeiten, P1 bis P6 | siehe oben | -3,1 ms |
| rsx | Grenzen für verdeckte Pixel, Figuren vor den Wänden | 3c81a0, 4158a0 | nur Grafikchip, zählt bei 500/650 |
| pred | kurze Vorausberechnung des Spielers | 119334, 118e54 | -2,0 +- 0,2 ms |
| light | Licht der Figuren neu geschrieben | 3d3414 | -0,32 +- 0,12 ms |
| cull | Kugel- und Quadertest, vier Ebenen auf einmal | 985658, 985580 | -0,18 +- 0,15 ms |
| poly | Sichtfenster gegen Ebenen, vier mal vier Ecken auf einmal | 3ebd38 | -0,13 +- 0,08 ms |
| snd | Tonzähler nur rechnen, wenn ihn jemand liest | 5f520c, 5f4ea0 | -0,23 +- 0,09 ms |
| pre | Vorausladen in 16 Schleifen über die Objektliste | Liste PRE in mkpatch.py | -0,78 +- 0,10 ms |

pred, light, cull, poly und pre zusammen, im selben Spiel alle 1,5 s umgeschaltet: -3,71 +- 0,16 ms (39,4 -> 46,1 FPS, Runde 20, 700/850).

Runde 20, je vier Durchgänge im selben Lauf (`src/bench.py`, `logs/bench/original.json`, `v16.json` und `v17.json`, 2026-12-30), Bilder je Sekunde:

| Takt | Fassung | stehen | schießen | laufen | drehen | Durchschnitt |
|---|---|---|---|---|---|---|
| 500/650 | Original | 32,1 | 34,5 | 32,3 | 39,3 | 34,3 |
| 500/650 | Version 16 | 40,7 | 41,5 | 42,6 | 49,7 | **43,3 (+26 %)** |
| 500/650 | Version 17 | 40,0 | 41,8 | 42,1 | 50,2 | **43,2 (+26 %)** |
| 700/850 | Original | 35,1 | 33,8 | 34,5 | 37,9 | 35,3 |
| 700/850 | Version 16 | 46,8 | 45,4 | 46,9 | 50,0 | **47,2 (+34 %)** |
| 700/850 | Version 17 | 48,5 | 47,5 | 47,6 | 53,4 | **49,1 (+39 %)** |

Übertakten allein bringt beim Original 0,9 FPS, mit Version 16 3,8 FPS, mit Version 17 5,9 FPS. Bei 500/650 bremst der Grafikchip, dort bringt Version 17 nichts dazu.
`build/patch/zm_all7.elf` = Version 17: 561 geänderte Befehle, 18800 Byte eigener Code, Arbeitsspeicher 0x2c90e40..0x2c960e0, Fassungen „Zombies 17 Leicht“ und „Zombies 17 Zum Spielen“. Version 12 (fig, main, rsx) lag bei 700/850 bei 41,8 bis 46,2.

### Verdeckte Pixel (rsx)
- Der Grafikchip verwirft verdeckte Pixel blockweise (Z-Cull). Das Spiel setzt die Grenzen im Hauptdurchgang auf ffff/ffff, damit verwirft er fast nichts. Neu 0x20/0x100.
- Kommandos: 0x1ea4 SET_ZCULL_CONTROL0 = Format<<4|Richtung, 0x1ea8 CONTROL1 = vorwärts<<16|zurück, 0x1eac SCULL_CONTROL, 0x1d84 ZCULL_EN = Stencil<<1|Tiefe,
  0x1438 CLEAR_ZCULL_SURFACE, 0x234 INVALIDATE_ZCULL, 0x17cc Pixelzähler an, 0x17c8 löschen, 0x1800 Bericht holen.
- 3c5ec4 setzt am Bildanfang ZCULL_EN 3 und 0100/0100, Schritt 10 (3c815c) 0/ffff für die Tiefe, Schritt 13 (3c81a0) ffff/ffff für den Hauptdurchgang.
- Erst mit den neuen Grenzen lohnt es sich, die Figuren vor den Wänden zu zeichnen. Die ältere Notiz "Reihenfolge bringt nichts" galt nur mit den alten Grenzen.
- Zombies stehen nicht im Tiefendurchgang. Der Tiefenpuffer ist Gleitkomma (0x427428).

### Kurze Vorausberechnung (pred, `src/patch/pred.c`)
- Das Original beginnt mit jedem Serverstand (20 je Sekunde) von vorn und rechnet alle Eingaben seither noch einmal, drei- bis viermal die ganze Bewegung.
- Neu: Der Verlauf der eigenen Rechnung bleibt gespeichert (16 Eingaben, je bis 60 Wörter). Stimmt der Serverstand für Zeit T mit dem damals Gerechneten überein, bleibt das neueste Ergebnis stehen. Bei jedem echten Unterschied wird alles gerechnet wie im Original.
- Regeln nach Byte-Versatz im Spielerzustand: 1 nur die eigene Rechnung schreibt sie (144, 240, 652, 656, 1764, 1772, 2364). 2 läuft mit fester Geschwindigkeit auf ein Ziel zu (312, 684, 688).
  3 Unterschied unter 0,02 (60-68, 1460, 1464, 1568, 1572, 2312, 664). 4 Bit 0x10 von 28 egal. 5 Winkel bis auf ganze Drehungen (188-196). 6 schreibt nur der Server, übernehmen (304, 1604, 1648, 2292 und
  die Hitze der 15 Waffen: 756 + 40 n). 7 Serverwert plus eigene Änderung (1456). 8 Ereigniszähler, nur die obere Hälfte zählt (496). 9 Position bis 0,25 Zoll = 6 mm (48-56), im Stand bis 8 Zoll.
- **Seit Version 18:** Die Hitze der Waffe (876 bei der vierten) änderte sich bei jedem Schuss nur auf dem Server und machte die Abkürzung wirkungslos: beim Treffen hielt sie nur in 24 von 160 Fällen, jetzt in 119 von 160.
  `follow()` führt die Position nach (höchstens 0,12 Zoll je Serverstand, das Spiel hält 0,125 Abstand zu Wänden), statt die Abweichung stehen zu lassen. Mittlerer Fehler gegen die ganze Rechnung 0,02 bis 0,03 statt 0,03 bis 0,18 Zoll (beim Laufen durch die Menge unverändert 0,1).
- Gemessen (ein Zombie, 700/850, 32 Anläufe im Wechsel): Aufschlag beim Treffen 1,13 +- 0,05 -> 0,89 +- 0,06 ms.
- Ohne die Regeln 2292 und 496 griff der kurze Weg beim Laufen nur in einem Viertel der Fälle, jetzt in 85 bis 98 %. Im Gedränge liegt der Server dauerhaft etwa 0,1 Zoll daneben, deshalb Regel 9.
- **Probiert und weggelassen** (`build/pred_shift.c`): größere Abweichungen im Gedränge verschieben, wenn die Kollisionsprüfung des Spiels den Weg frei meldet (72be68(pm, ergebnis, von, mins pm+400, maxs pm+412, nach,
  Nummer, Maske pm+132); Ergebnis +16 Anteil, +52/+53 steckt fest). Die Abkürzung hielt dann unter Dauerfeuer in 80 statt 27 %, das Bild wurde aber nicht schneller (-0,08 +- 0,21 ms, ohne Feuer -0,10 +- 0,10).
- `src/pred.py test` lädt eine Fassung, die nur vergleicht (Konflikte und falsche Proben je Wort), `src/predtest.py` prüft 14 Bewegungsarten, `src/walktest.py` 13 Wege mit Original und neu: Endpunkte gleich auf 1 bis 3 Einheiten.
- Sprinten schaltet bei jedem zweiten Versuch um, mit beiden Fassungen gleich (`src/sprinttest.py`). Schalter: 0x2c91300 = 1 schaltet ab.

### Vorausladen (pre, `src/patch/pre.S`)
- Je Bild geht das Spiel ein Dutzend Mal durch bis zu 460 Einträge zu 376 Byte (Liste bei Serverstand + 11936, Anzahl + 11920) und holt Felder aus den Objekten zu 1592 Byte (Tabelle [0xf373fc]). Beides zusammen ist doppelt so groß wie der L2-Speicher.
- Die Zusätze springen am ersten Befehl der Schleife ein, laden einige Einträge voraus (`dcbt`) und benutzen nur Register, die die Schleife vorher überschreibt (`src/live.py`). Am Ergebnis kann sich nichts ändern.

## Härteste Szene: Todbringer in die volle Menge (2026-12-30, Version 16, 700/850)

TEE hat gemeldet: Minigun auf 25 Zombies, die Bilder brechen ein und der Grafikchip wird sofort kühler. Nachgestellt mit `src/crowd.py` (fester Platz, endlose Zombies,
`src/give.py` gibt die Waffe) und mit Stichproben belegt.

| | Zeit je Bild | Bilder je Sekunde |
|---|---|---|
| volle Menge, kein Schuss | 24,1 ms | 41,5 |
| die ersten 50 Bilder mit Feuer | 26,6 bis 26,9 ms (längstes 42) | 37 |
| schlimmste Phase, 0,6 bis 2,8 s nach dem ersten Schuss | 30,3 ms | 33 |

- **Ursache ist allein der Prozessor (PPE).** Der Grafikchip wartet auf Befehle, deshalb wird er kühler. Mehr Grafiktakt hilft dort nicht.
- Hauptthread +5,6 bis +8 ms je Bild: eigene Treffertests 1,5 bis 2,0 (27 bis 28 Schuss je Sekunde, je Schuss etwa 4 Strahlen beim Client und 5 beim Server, rund 490 Objekttests),
  Warten auf Jobs im Renderer +1,7 bis 2,3, Physik fallender Körper +1,2, Serverstand und Effekte +0,7 bis 0,9, Vorausberechnung +0,4 bis 1,4. Keine einzelne Funktion ragt heraus (größte 0,43 ms).
- Server 21 -> 27 ms je Bild, Ton auf dem Helfer bis 8,3 ms (Raumsuche 5f4288 2,8 bis 4,7).
- Der PPE hat zwei Hardware-Threads. In der vollen Menge wollen Haupt, Server und Helfer 47 bis 50 % der Zeit gleichzeitig rechnen (`src/awake.py`): Er ist voll.

Schritte der Szene (Aufrufstelle -> Funktion, ms je Bild ruhig / Menge / Menge mit Feuer):

| Stelle | ruhig | Menge | Feuer |
|---|---|---|---|
| 16e030 -> 418dec (Texturrunde) | 0,75 | 0,68 | 0,65 |
| 16e2b4 -> 1538a0 (Serverstand) | 0,76 | 1,03 | 1,88 |
| 16e2d0 -> 6753ac (Physik) | 0,06 | 1,03 | 2,19 |
| 16e7a8 -> 16b87c (Animationszeit aller Objekte) | 1,00 | 1,06 | 1,04 |
| 16e7c4 -> 96d90 (Figuren) | 4,09 | 4,92 | 4,90 |
| 16eb48 -> 113ae8 (eigene Schüsse) | 0 | 0 | 1,48 |
| 16f218 -> 417d00 (Portale, Sichtfenster) | 0,97 | 1,07 | 1,28 |
| 16f42c -> d1e70 (Renderer) | 5,21 | 6,94 | 8,64 |
| Vorausberechnung | 1,9 | 2,5 | 3,2 |

PPE-Jobs je Bild in der Menge (`src/ppujobs.py`): Helfer 5f9834 Ton 10,1 ms (mit Feuer 13,7), 433b74 Nachladen 2,0. Auf dem Hauptthread d1de8 1,07, e468c 0,95, e3734 0,81, 3e7508 0,73, 43dcfc 0,63.

### Härteste Szene, Original gegen Patch (gleicher Ablauf, frischer Start, 700/850, `crowdbase.py` und `crowd.py`)

| | Original | Version 16 | Version 17 |
|---|---|---|---|
| Horde ohne Schuss (4 Messungen) | 26,9 ms = 37,2 FPS | 20,4 ms = 49,1 FPS | 19,7 ms = 50,8 FPS |
| Dauerfeuer mit der Minigun (8 Messungen) | 32,9 ms = 30,4 FPS | 27,4 ms = 36,5 FPS | 26,8 ms = 37,3 FPS |

Der Mittelwert schwankt hier um etwa 0,7 ms. Genauer ist der Vergleich 16 gegen 17 durch Umschalten in derselben Szene, siehe unten.
Bilder mit der Horde direkt vor der Kamera (`zpic.py`, alle Teile an gegen alle aus, vier Richtungen): höchstens 4 von 255 Stufen Unterschied. Mit Version 17 und je acht Bildern im Wechsel (`zpicn.py`): nur einzelne Punkte (höchstens 51 im ganzen Bild über 2 Stufen, alt/neu bis 16), alt/alt ebenfalls bis 16.
Beim Dauerfeuer schläft der Hauptthread 44 bis 45 Mal je Bild und wartet auf (`spewait.py`): nuge_physics 9,6, nuge_physics_collision 6,9, r_sceneents 6,7, entity_offload_spu 4,3, fx_update_portalled 3,5,
fx_post_update 3,1, r_dpvs_dynmodel 2,8, fx_marks_draw 2,1, postprocess 1,7. Bei der Physik sind alle sechs SPEs wirklich beschäftigt.

### Vergleich in der vollen Horde bei beiden Takten (2026-12-30, `crowdbase.py`, je fünf Durchgänge)

| | Original | Version 18 | Version 19 |
|---|---|---|---|
| 500/650 ohne Schuss | 30,9 ms = 32,4 FPS | 24,5 ms = 40,8 FPS | 23,1 ms = 43,2 FPS |
| 500/650 Dauerfeuer | 36,9 ms = 27,1 FPS | 29,4 ms = 34,1 FPS | 27,7 ms = 36,1 FPS |
| 700/850 ohne Schuss | 25,8 ms = 38,8 FPS | 19,6 ms = 50,9 FPS | 19,5 ms = 51,2 FPS |
| 700/850 Dauerfeuer | 34,9 ms = 28,6 FPS | 26,0 ms = 38,5 FPS | 26,1 ms = 38,3 FPS |

Version 19 (Teil fpo: kurze Effektprogramme und mindestens 8 Register) hilft dort, wo der Grafikchip bremst, also bei 500/650. Umschalten in derselben Szene: 500/650 ohne Feuer -0,53 +- 0,09 ms (nur kurze Programme), im Dauerfeuer -1,24 +- 0,30, -1,08 +- 0,51 und -0,11 +- 0,58 ms (drei Reihen);
700/850 ohne Feuer +0,08 +- 0,11 ms, dort bremst die PPE.

### Version 17: fünf neue Teile (Unterschied in der vollen Horde, 700/850, `crab.py`)

| Teil | Stellen | Was | ohne Feuer | mit Feuer |
|---|---|---|---|---|
| prio | 18528, 1875c | Wer auf Jobs wartet, senkt nicht mehr seine Priorität | in „alle“ | -0,50 +- 0,18 ms |
| prio | 19430 | Erst nachsehen, dann 50 µs schlafen | -0,39 +- 0,12 ms | in „alle“ |
| room + scan | 5f4288 und 433828, 433650, 4336b8 | Raumsuche des Tons mit Vektoren, Pause nach nutzlosem Laden | -0,42 +- 0,20 ms | |
| poll | 4ace7c, 58c8f4 | Onlinestatus und Liste der Kontroller höchstens alle 100 ms abfragen | -0,23 ms | -0,14 ms |
| alle bis hier | | | **-0,80 +- 0,07 ms** (47,4 -> 49,2 FPS) | **-1,26 +- 0,20 ms** (39,6 -> 41,7 FPS) |
| lock | 6296b8 | Eine Sperre 200-mal statt 10-mal versuchen, bevor der Thread 50 µs schläft | -0,26 +- 0,10 ms | -0,25 +- 0,22 ms |

- **18434 führt PPE-Jobs aus**, für den Helfer endlos (r5 = 0) und für jeden wartenden Thread in einer Runde (r5 = 1, Aufruf 19428 in 192ec). War der gefundene Job noch nicht bereit, setzte sich der Thread auf Priorität
  1014 ([deda08], gesetzt in 593aac), also hinter Server 1010, Helfer 1012 und Nachladen 1013, schlief 50 µs und wartete dann, bis ein Hardware-Thread frei war: 0,8 ms je Bild beim Dauerfeuer. Danach schlief 192ec noch einmal 50 µs.
- **192ec schlief nach jeder Runde**, auch wenn der Zähler (0(r29) gegen r31) durch den eben selbst gerechneten Job schon am Ziel war.
- 5ad828/5ad8cc sind echte Sperren (629648 rein, 629748 raus; Zähler je Thread r13-28548+4n, Wort 2612c2c+4n), nicht nur Messmarken: nie entfernen.
- cellPadGetInfo2 meldet „Zuordnung geändert“ (Bit 2 in port_status) nur einmal. `poll.S` löscht es deshalb in der gemerkten Liste.
- **Falle:** Eine Importstelle sichert r2 bei 40(r1), der Aufrufer lädt es von dort zurück. Wer den Import überspringt, muss `std 2,40(1)` selbst machen, sonst hängt das Spiel.

Ohne Gewinn: 30 oder 15 statt 50 µs schlafen; Helfer ohne Senken der Priorität (-0,07 +- 0,08); 1000 statt 200 Versuche; tmp, tex (Vorausgreifen beim Nachladen), srv; Helfer vor Server oder Hauptthread.
**Schadet:** pace (Texturrunde höchstens alle 26 ms, +1,30 +- 0,23 ms) und upd (438894, hält das Texturladen an, nie benutzen). Die alten Quellen liegen in `build/vor17`.

Offene Ideen für später: 16b87c (1,0 ms) in die Wartezeiten der Physik legen (6753ac, 0,5 bis 0,95 ms schlafend), dafür noch zu klären, ob die Physik die Animationsbäume liest; 282a6c wartet mit 50 µs Schlaf auf eine Nummer (0,1 ms beim Feuern).

Offene Idee: 417d00 (1,0 bis 1,3 ms) und 418dec (0,7 ms) auf einem eigenen Thread neben den Figuren rechnen. `src/race.py` findet zwischen 417d00 und den Schritten dazwischen keine
gemeinsamen globalen Daten außer 0x2612c2c (Sperrzähler). Zeiger, Stapelspeicher (627010/62d300) und Threadspeicher sind noch nicht geprüft. Weil der PPE voll ist, wird der Gewinn kleiner als die Rechenzeit.

## Was ein Treffer kostet (2026-12-30, `src/onehit.py`, `src/hitpair.py`, `src/hitprof.py`)

Ein einzelner Zombie läuft auf die Spielfigur zu, Feuer und Pause wechseln alle 0,9 s in derselben Annäherung, die Zeit jedes Bildes schreibt `patch/tl.S` mit.

| Szene | Takt | ohne Feuer | bei Treffern | Aufschlag |
|---|---|---|---|---|
| ein Zombie, Version 17 | 700/850 | 15,21 ms (65,8 FPS) | 16,40 ms (61,0 FPS) | +1,19 +- 0,10 ms |
| ein Zombie, dazu Teil stat | 700/850 | 15,23 ms | 16,22 ms (61,6 FPS) | +0,99 +- 0,08 ms |
| anderer Start: mit stat, Abkürzung alt | 700/850 | 15,37 ms (65,1 FPS) | 16,50 ms (60,6 FPS) | +1,13 +- 0,05 ms |
| derselbe Start: Version 18 (stat und neue Abkürzung) | 700/850 | 15,16 ms (66,0 FPS) | 16,06 ms (62,3 FPS) | +0,89 +- 0,06 ms |

- Es gibt keinen einzelnen Schuldigen. Aufschlag je Bild auf dem Hauptthread (Stichproben, 11,5 Treffer je Sekunde): Effekte und Zeichenlisten 0,6 ms, Vorausberechnung 0,41, Serverstand 0,22, Skripte der Anzeige 0,21 (4597d8, vorher hier falsch als „Start der Effekte“), eigene Schüsse 0,18.
  Server: Schüsse +0,50, Skripte +0,31, Senden +0,27. Ton +0,39.
- In der vollen Horde mit Todbringer (Hauptthread, je Bild): Zeichenlisten +1,75, Physik 6753ac +1,72, eigene Schüsse 113ae8 +1,58, Vorausberechnung 1197c8 +1,22, 1538a0 +0,87, 152358 +0,77.
- Der Hauptthread ist dort 20,4 von 22,9 ms beschäftigt. Einsparungen auf Server und Helfer kommen deshalb kaum im Bild an.

- Noch offen (Lauf `src/chain18b.sh` am 2026-12-30 nicht zustande gekommen): derselbe Versuch mit dem Original, und 500/650 (bisher widersprüchlich: alte Abkürzung +0,23 +- 0,21 ms, neue +0,95 +- 0,13 ms).
  Die Aufschläge stammen aus verschiedenen Starts, von Start zu Start schwankt derselbe Stand um etwa 0,1 ms.

### Ein Zombie unter Beschuss, Original gegen Version 18 (2026-12-30, `hitab.py`, ohne 60er-Grenze)

| Platz | 500/650 Original | 500/650 Version 18 | 700/850 Original | 700/850 Version 18 |
|---|---|---|---|---|
| frei (1400, -5335) | 48 FPS | 54 FPS (+12 %) | 48 FPS | 67 FPS (+39 %) |
| teuer (857, -5331) | 38,6 FPS | 40,5 FPS (+5 %) | 43 FPS | 54 FPS (+25 %) |

Aufschlag je Bild beim Treffen: Original 1,05 bis 1,3 ms, Version 18 bei 500/650 0,9 bis 1,1 ms, bei 700/850 0,47 (frei) und 0,79 ms (teuer).

### Einzeln abgeschaltet: was am Treffer kostet (2026-12-30, Version 18, 700/850)

`src/hitab.py` (Salven zu 640 ms, zielt mit L1, schaltet von Salve zu Salve um), ein Zombie:

| Zustand | Aufschlag beim Treffen |
|---|---|
| alles normal | +0,60 +- 0,05 ms |
| ohne Effekt an der Trefferstelle (Blut, 284b18 -> nop) | +0,33 +- 0,11 ms |
| ohne jeden neuen Effekt (28b3d0 -> 14d3c) | +0,21 +- 0,08 ms |
| ohne altes 2D (cg_draw2D) | +0,65 +- 0,13 ms |
| Spuren nicht gezeichnet (fx_marks_draw 0) | +0,53 +- 0,11 ms |

- Schüsse an die Wand kosten +0,69 +- 0,03 ms, ohne den Einschlageffekt -0,08 +- 0,03 ms. Der Effekt am Einschlag ist also der größte Einzelposten, bei jeder Waffe. Bleibende Spuren kosten wenig (0,15 ms, mit und ohne Feuer gleich).
- Dauerfeuer über 2,4 s (`src/hitprof2.py`): +1,45 und +1,79 ms (zwei Plätze), ohne neue Effekte +0,91 und +0,93 ms. Der Rest auf dem Hauptthread: Skripte der Anzeige +0,4, Anordnen +0,3, Zeichnen +0,25, Serverstand +0,3 bis +0,5, eigene Schüsse +0,2.
- 500/650 (`src/hitpair.py`): 19,51 -> 19,96 ms, +0,45 +- 0,06 ms.

**Volle Horde, Todbringer im Dauerfeuer, 700/850** (`src/crowdfx.py 10`): normal 23,80 ms (42,0 FPS), ohne neue Effekte 21,36 ms (46,8 FPS), -2,44 +- 0,23 ms. Nur ohne Effekt an der Trefferstelle -0,91 +- 0,59 ms.

**Der Grafikchip dabei** (`src/hitgpu.py`, `src/crowdgpu.py`, Stand des Chips alle 200 µs, je Zeichenschritt):

| Szene | Chip arbeitet | leer | Schritt EMISSIVE_FX |
|---|---|---|---|
| ein Zombie, Platz 857, ohne / mit Treffern | 17,70 / 18,97 ms | 0 / 0 | 0,85 / 2,03 ms |
| ein Zombie, Platz 1400, ohne / mit Treffern | 12,46 / 13,65 ms | 2,3 / 1,6 | 0,82 / 1,86 ms |
| Horde, ohne / mit Dauerfeuer (Bild 21,0 / 30,0 ms) | 17,8 / 20,3 ms | 2,2 / 8,6 | 1,80 / 4,32 ms |

- Beim einzelnen Zombie steckt der ganze Mehraufwand des Chips im Schritt EMISSIVE_FX, und ohne den Effekt an der Trefferstelle ist er weg. Wo der Chip schon voll ist (Platz 857), kostet ein Treffer deshalb 1,0 bis 1,3 ms.
- In der Horde bremst bei 700/850 der Prozessor (Chip 8,6 ms leer). Bei 500/650 ist der Chip fast genauso weit.
- **Grund:** Die Effektflächen benutzen sehr lange Pixelprogramme. Von 36 Aufrufen gehören 23 zu EINER Grundform mit 92 Befehlen und 8 zu einer mit 89 (`src/fpstat.py`, `src/passlist.py`). Rund 40 % davon rechnen nur eingebaute Zahlen aus (`src/fpopt.py cs7 36`: 81,6 -> 49,6 Befehle, grob 25 -> 16 Takte je Pixel).
  Innerhalb der Grundform unterscheiden sich nur wenige Zahlen (Stufen wie {0; 0,64448; 0,0588; 1} und der Abstand für weiche Kanten). Bei Wänden, Modellen und Figuren bringt dasselbe Vorrechnen 5 bis 9 %. Zwölf Grundformen decken 75 % aller Aufrufe ab.
- Die Programme werden für jedes Material kopiert und mit Zahlen versehen (Ringe im VRAM ab 0xcdfa0000 und 0xce3a0000, je 0x148000, rund 540 Kopien und 1160 KB je Bild). Das macht der SPE-Job r_shaderpatch_ps3, siehe nächster Abschnitt.
- Kantenglättung (31c7840, 45 Befehle) und Farbkorrektur (31dc980, 19 Befehle) sind schon kurz, dort ist nichts zu holen.

### Der Job r_shaderpatch_ps3: hier werden die Pixelprogramme gekürzt (`src/spe/`)

SPE-Programm 0xbe8680, 32672 Byte, Datensatz 0x1cc5ae8, angemeldet bei 43e604. Herausgezogen und zerlegt: `build/spe/r_shaderpatch.bin/.txt` (Anzeige mit `build/spe/fn.sh r_shaderpatch von bis`).
**Es liegt im lokalen Speicher ab 0x4000** (Versatz x im Abbild = 0x4000+x). In der Zerlegung sind die Adressen hinter `lqr/stqr` ohne, die von `ila/lqa` mit den 0x4000. Belegt bis 0x37580, beim Start jedes Jobs wird 0x37300 bis 0x37580 gelöscht.

| Speicher | Inhalt |
|---|---|
| 0xc710 | Wort 2: Adresse der Vorlage im Hauptspeicher (Kennzeichen des Programms) |
| 0xc720 / 0xc730 / 0xc750 | Adresse und Länge des Programms / Länge des fertigen Programms in Byte / Zahl der Register |
| 0xc770 | Kopf der Vorlage: Byte 1 Schalter (Bit 0 Tiefe aus dem Programm, 0xc0 für 0x1d60, Bit 3 feste Sprünge auflösen), Byte 2 Register, Byte 3 Zahl der Konstanten |
| 0xc800 | Vorlage (73 KB) |
| 0x1e600 | aktuelle Konstanten, je 16 Byte |
| 0x1ea80 | Kommandopuffer |
| 0x1ed80 bis 0x2ed80 | fertiges Programm (64 KB Platz, gebraucht werden höchstens rund 6 KB) |

- 0x300 arbeitet eine Liste von Einträgen ab (Kennbyte 0xc8 Sprung, 0xc9 Ende, 0xca Eintrag). Wechselt die Vorlage, lädt es sie über einen Zwischenspeicher (0x3278) und packt sie aus (0x3be8, 0x1210).
- Je Konstante: Byte 0 Schalter (Bit 7 = kommt aus dem Eintrag), Byte 1 Zahl der Einsatzstellen minus 1, danach Halbwörter mit den Stellen (mal 16 = Versatz im Programm). Neue Werte werden halbwortweise gedreht und mit den alten verglichen, nur Änderungen lösen eine neue Kopie aus.
- Ab 0xa40: Das fertige Programm wird nach 0x1ed80 kopiert (0x100) oder über 0x4360/0x3e30 umgeschrieben. Danach holt 0x43f0 (atomare Addition) Platz im Ring (128er-Schritte), 0x2f40 schreibt ins VRAM, und ab 0xb50 entstehen die Kommandos 0x8e4 (Adresse), 0x1ff4, 0xb40 und 0x1d60 (Register << 24 | 0x400 | Schalter & 0xc0 | 14 bei Tiefe).
- **Einstieg:** Versatz 0xaa0 (`hbrr`, nur ein Hinweis) direkt vor dem Platzholen, dort sind keine flüchtigen Register in Gebrauch. `stub.s` liegt auf der Textausgabe bei 0x5900, die das Spiel nur vor einem Halt benutzt (Aufruf 0x470 wird zu nop), und holt den Kürzer beim ersten Programm eines Jobs nach 0x20e00.

**Der Kürzer** kennt am Einstieg alle Zahlen: Er rechnet vorwärts aus, was schon feststeht, streicht rückwärts alles, was niemand mehr braucht, und vereinfacht (mal 0, mal 1, plus 0). Am Ergebnis ändert sich nichts.

- `fpo.c` ausführliche Fassung für den PC, `fpov.c` erste schnelle Fassung mit Vektorbefehlen für die SPE (ohne Verfolgen von Kopien und ohne Packen mehrerer Konstanten, beides brachte unter 1 %), **`fpow.c` aktuelle Fassung** (fast ohne Verzweigungen, bitgleich mit `fpov.c`), `fpo_spu.c` Rahmen im Job (Schalter, Zähler, Tabelle je Vorlage: lohnt sich oder nicht, Register-Regel), `build.sh` baut.
- Kopf des SPE-Codes (8 Wörter, in Version 19 bei 0xdc8400): Kennzahl 0x2b0b3; Schalter (1 an, 2 zählen, 4 jedes Programm); kürzestes Programm in 16-Byte-Einheiten (30); Adresse der Zähler; Adresse der Tabelle (512 Byte); kleinster Gewinn in 1/256 (40); Mindestzahl Register (8); Regel dazu (1 = mindestens, 0 = zusätzlich, + 16*n nur Programme mit n Texturen).
- `fpotest.c` rechnet jedes Programm vorher und nachher mit 300 bis 400 Zufallseingaben durch: 972 Programme (136 Grundformen), 0 Abweichungen. Gegenprobe: lässt man einzelne Befehle weg, fällt das in 910 von 1066 Fällen auf.
- `spusim.py`, `simtest.c`, `all.sh`: übersetzt den echten Maschinencode samt Teilen des Jobs nach C und zählt Takte. Damit läuft der SPE-Code am PC, bevor er auf die Konsole kommt.

| Befehle je Aufruf | vorher | nachher |
|---|---|---|
| Effekte (34 Programme aus drei Bildern) | 78,2 | 48,0 |
| Blut | 90 / 89 / 72 / 81 / 67 | 54 bis 59 / 52 / 45 bis 50 / 51 / 50 |
| Regen | 22 (3 Register) | 12 (2 Register) |
| Wände, Modelle, Figuren | 92 bis 124 | 4 bis 8 % weniger, Schritt 31 12 % |

- Rechenzeit je Effektprogramm: 227 us in der ausführlichen Fassung, 25,2 us mit `fpov.c`, 17,7 us mit `fpow.c` (Nachbau; auf der Konsole 27,3 und 18,0 us). 70 bis 90 Programme je Bild, zusammen 1,3 bis 1,6 ms auf den SPEs.
- Alle Programme zu kürzen lohnt sich nicht (in der Horde ohne Feuer -0,28 statt -0,53 ms), dafür müsste die Rechenzeit auf etwa 10 us sinken oder ein Zwischenspeicher für fertige Programme her: Zwischen zwei Bildern sind in Schritt 18 95 von 104, in Schritt 17 51 von 124 und in Schritt 15 11 von 69 Programmen gleich.
- Bildvergleich in eingefrorenen Szenen (`fpopic.py`, Szene im Bildspeicher vor der Nachbearbeitung): kurz gegen lang 200 bis 500 verschiedene Pixel von 691200, genauso viele wie zwischen zwei gleichen Bildern. Der Arm der Spielfigur wechselt auch im Pausenmenü manchmal die Stellung (16500 Pixel), das passiert ebenso ohne Umschalten.
- Im Spiel ausprobieren: `src/fpospe.py load|on|off|stat|out` (lädt den Kürzer in die laufende Messfassung), `src/crowdgpu.py 3 none,none+,fire,fire+` (Chipzeit in der Horde), `src/fpopic.py` (Bildvergleich in eingefrorener Szene).

### Mindestens 8 Register je Pixel (2026-12-30, Version 19, `src/pausab.py`, `src/pausgpu.py`)

Die Zahl der Register eines Pixelprogramms (0x1d60, Bits 24 bis 31) bestimmt, wie viele Pixel der Grafikchip gleichzeitig in Arbeit hat. Die Programme des Spiels brauchen meist nur 4 bis 6, lesen aber 6 bis 13 Texturen. Dann sind so viele Pixel unterwegs, dass sie sich im kleinen Texturspeicher des Chips gegenseitig verdrängen. Mit einer höheren Angabe wird das Bild schneller fertig, gerechnet wird dasselbe.

Bildzeit in eingefrorenen Szenen (Pausenmenü, Runde 20, 500/650, nur der Chip zählt), kurze Programme an:

| Regel | Platz 857, Blick 0 (teuer) | Platz 857, Blick 90 | Platz 1400, Blick 180 | Mittel |
|---|---|---|---|---|
| wie im Spiel | 23,8 bis 25,2 ms | 18,8 bis 20,1 | 22,5 bis 23,6 | |
| 4 mehr | -0,78 | +0,01 | -0,44 | -0,40 |
| 8 mehr | -0,45 | +0,07 | -0,50 | -0,29 |
| 12 mehr | +0,05 | +0,84 | +0,07 | +0,32 |
| **mindestens 8** | -0,89 / -0,70 / -0,62 | -0,09 / -0,17 / -0,26 | -0,43 / -0,12 / -0,63 | **-0,47 / -0,33 / -0,51** |
| mindestens 9 | -1,01 | -0,16 | -0,31 | -0,49 |
| mindestens 10 | -1,08 | +0,03 | -0,18 | -0,41 |
| mindestens 12 | -0,78 | -0,01 | -0,45 | -0,41 |
| mindestens 16 | -0,63 | +0,38 | -0,28 | -0,18 |

- **Kandidat für Version 20 (`src/spe/fpo_spuk.c`, gebaut mit `MAIN=fpo_spuk.c D=spe4 sh all.sh fxseq.blob`):** merkt sich im lokalen Speicher die letzten neun fertigen Programme (Prüfsumme über 128 Bit, höchstens 80 Einheiten lang). Auf der Zeichenfolge zweier aufgenommener Bilder (90 Programme, 29 verschiedene) 18,0 -> 6,9 us je Programm, 0 Abweichungen, 9632 Byte.
  Nur am PC geprüft. Beim Start jedes Jobs wird die Marke 0x374f0 gelöscht und alles neu geladen, der Speicher gilt also nur innerhalb eines Jobs. Wie viele Treffer es im Spiel gibt, zeigt der fünfte Zähler (Schalter 2).
- Fest eingebaut (Version 19, kurze Programme und Register zusammen, `pausab.py` mit `BUILD=bo3zm19m`): 500/650 Runde 1 -0,46 / 0,00 / -0,19 ms, 700/850 Runde 20 teurer Platz -0,62 (19,22 -> 18,60 ms), Blick 90 -0,18 ms. Umschalten: `code dc8404 0|1` und `code dc8418 0|8`.
- Bildvergleich Version 19 an gegen aus (`fpopic.py fp24 2 0,1,1,0`): 111, 138 und 1161 verschiedene Pixel, aus gegen aus 1056.
- Je Schritt (teurer Platz, mindestens 9): Figuren LIT -0,22 von 4,0 ms, LIT_STATIC_MODEL -0,12 bis -0,19 von 2,2, LIGHTMAP_BSP -0,08, EMISSIVE_FX -0,08, DEPTH_HACK -0,07, LIT_BSP höchstens -0,1 von 5,0. Mit 24 Registern wird LIT 1,0 ms und TRANS 0,5 ms langsamer.
- Nur Programme mit vielen Texturen anzuheben bringt weniger (ab 6 Texturen gleich gut, ab 9 fast nichts).
- Das Spiel hat dafür selbst einen Schalter: Byte 1200 im Zeichenzustand (gesetzt mit 42960c, auf 0 bei 42a3a4, wirkt als max(Register, min(Wert, 48))). Es benutzt ihn nur für einen Durchgang der Nachbearbeitung (45 bei 3d4d90). Über diesen Schalter erreicht man auch die festen Programme, das bringt aber nichts zusätzlich (-0,52 statt -0,51 ms). Deshalb sitzt die Regel nur im SPE-Code.

### Nachbearbeitung: was die zwei Vollbild-Programme kosten (500/650, Horde, `statab.py`)

- Kantenglättung (FXAA, 31c7840, 45 Befehle) 0,75 +- 0,05 ms mehr als bloßes Kopieren, Farbkorrektur (31dc980, 19 Befehle, 32er Farbwürfel) 0,77 +- 0,16 ms. Die ganze Nachbearbeitung sind 3,2 bis 3,4 ms.
- TEX statt TXL in der Kantenglättung (gleiches Bild, die Textur hat nur eine Stufe): kein Unterschied (+0,04 +- 0,09 ms).

### Anzeige (HUD) schneller: gebaut, gemessen, nicht übernommen (`src/patch/hud.S`)

- Aufbau: 4597d8 Skripte (LUI), 53deb4 anordnen, 53d948 zeichnen (Bäume 795c64 und 796e40). 594 Elemente werden angeordnet, 460 beim Zeichnen besucht, davon 241 ganz durchsichtig. Zusammen 1,65 ms je Bild ohne Feuer, etwa 2,3 ms bei Dauerfeuer. Der Teil main (P2) legt diese Arbeit schon in die Wartezeiten der Szene.
- `hud.S`: durchsichtige Elemente früh überspringen, nächste Elemente vorausladen, leere Drehungen nicht einlegen, Matrizen mit VMX. Gleichheit geprüft (`src/hudtest.py`: 220 Elemente gleich, 6000 Zufallsfälle der Matrizen ohne Unterschied).
- Gewinn: Platz 857 -0,02 +- 0,04 ms, Platz 1400 -0,19 +- 0,03 ms, volle Horde im Dauerfeuer 0,16 +- 0,39 ms (kein messbarer Unterschied). Zu wenig für einen neuen Eingriff, deshalb nicht in der Fassung.
- Obergrenze: Anzeige ganz aus bringt 0,5 bis 1,0 ms ohne Feuer. Feinere Aufteilung der Effektaufgaben auf die SPEs: kein Gewinn (0,0 +- 0,1 ms).

### Runde 20 im gewohnten Ablauf (`src/bench.py`, je vier Durchgänge)

Je acht Sekunden Stehen, Schießen (zehn einzelne Schüsse, kein Dauerfeuer), Laufen und Umsehen. Die Zahlen sagen also wenig über Dauerfeuer in die Horde, dafür gibt es `crowdbase.py`.

| Fassung | 500/650 | 700/850 |
|---|---|---|
| Original | 34,3 FPS | 35,3 FPS |
| Version 17 | 43,2 FPS | 49,1 FPS |
| Version 18 | 43,0 FPS | 49,7 FPS |
| Version 19 | 44,3 FPS | 48,7 FPS |

Version 18 ändert hier nichts Messbares, sie hilft nur beim Treffen weniger Zombies.
Version 19 gegen 18 im selben Match umgeschaltet (`src/benchab.py`, alle zwei Sekunden, 700/850): +0,02 +- 0,13 ms (stehen +0,03, schießen +0,16 +- 0,52, laufen -0,09, umsehen -0,03), im Dauerfeuer in die Horde -0,15 +- 0,40 ms. Der Unterschied 49,7 zu 48,7 FPS kommt also vom Match. Für Unterschiede unter 1 FPS immer `benchab.py` nehmen, nicht zwei Läufe von `bench.py`.
Das Profil ist inzwischen flach: Unter Dauerfeuer kostet keine einzelne Funktion mehr als 2 % eines Threads (`prof.py mgd main self 16`, ebenso server).

### Teil stat (`src/patch/stat.S`)
- 5ee72c schickt nach jeder Änderung an der Statistik (jeder Treffer, jeder Abschuss) die geänderten Werte und prüft dafür 49.152 Marken Bit für Bit. `stat_scan` (Einsprung 5ee854) überspringt leere Wörter zu 32 Marken.
- `src/stattest.py`: 240 zufällige Fälle am PC, gleiche Aufrufe und gleiches Ende, 3.836.302 -> 435.418 Befehle. Im Spiel fällt der Aufschlag des Sendens von 0,49 auf 0,08 ms je Aufruf.
- Ein Zombie: -0,20 ms. Volle Horde mit Dauerfeuer: kein messbarer Gewinn (+0,14 +- 0,18 ms).
- Auch 0,7 ms weniger Rechenzeit auf dem Hauptthread (Abkürzung verschoben, siehe pred) brachten in der Horde nichts. Dort zählt die gesamte Last beider Hardware-Threads, nicht nur der Hauptthread.

### Wo der Grafikchip auch ohne Schuss bremst (2026-12-30, `src/hitgpu.py`, Version 18, 700/850)

TEE sieht an manchen Stellen der Karte rund 10 % weniger FPS, ganz ohne Kampf, dort wo viele Gebäude, Autos und Laternen im Blick sind. Das passt: Von den zwei Messplätzen ist der Chip
am ersten (857/-5331) schon ohne Schuss voll ausgelastet (17,7 ms), am zweiten (1400/-5335) hat er gut 2 ms Luft (12,5 von 14,9 ms). Unterschied je Zeichenschritt:

| Schritt | erster Platz | zweiter Platz | mehr |
|---|---|---|---|
| bewegliche Modelle (LIT, ein Zombie im Bild) | 3,36 | 1,97 | +1,39 |
| feste Modelle (LIT_STATIC_MODEL, LIGHTMAP_STATIC_MODEL) | 2,36 | 1,32 | +1,04 |
| Schatten (3dd758, 3dc0dc) | 2,26 | 1,13 | +1,13 |
| Durchsichtiges (TRANS) | 1,23 | 0,50 | +0,72 |
| Wände (LIT_BSP, LIGHTMAP_BSP) | 1,42 | 0,92 | +0,50 |
| Tiefe (3cd710) | 0,94 | 0,66 | +0,28 |
| Nachbearbeitung | 3,51 | 3,46 | +0,04 |

Für später: prüfen, welche Modelle am ersten Platz so teuer sind und ob Texturen der Grund sind (Test mit kleineren Texturstufen). Noch nicht untersucht.

## Texturen nachladen

- Plätze zu 3112 Byte ab 0x1c3fe00. 4324d8 sucht -> 431f48 Bilder, 432388 Modelle; 433068 startet, 42d884 fragt ab, 431990 nimmt in Betrieb (Eintrag+28 = 0: kein Speicher frei), 430ce0 bricht ab.
- 1cac444/445/446 Schalter (1cac446 ungleich 0: der Helferjob 433b74 tut nichts), [1cac420] Runde läuft, [1cac41c] Zahl der Blickpunkte, [1cac480] Helfer belegt, 437ca0 Runde des Hauptthreads.
- Das Spiel lädt dieselben zwei Texturen etwa 35-mal je Sekunde und wirft sie wieder weg, weil kein Platz frei ist. Das kostet nur den Helfer Zeit. `scan.S` macht danach eine Pause.

## Waffen geben (nur offline zum Messen, `src/give.py`)

`780960(u32 *aus, name)` Nummer zum Namen („minigun“ = 0x86), `3afc08(objekt, spieler, waffe, 0, [0x26165f0])` geben, `2f1ec8(objekt, waffe, 0)` Munition, `3b0ac4(0, waffe)` wechseln.
Objekte zu 848 Byte ab 0x17bb2e8, +468 Spielerzustand, +540 Gesundheit.

## Fremdes Projekt: PSUF

https://github.com/RafJaeger/psuf-ps3 (offener Code, veränderte MIT-Lizenz) hebt Bildgrenzen auf und schaltet Effekte ab, es beschleunigt nichts. Für BO3 Zombies nennt es „30 FPS Lock“ und
„Dynamic Resolution“. Beide Schalter (0x25e2d18, 0x25e18c8) werden in unserer EBOOT nur angelegt und nie gelesen, gemessen im Rauschen (-0,33 +- 0,39 ms).

## Messen
- `src/prof.py`, `src/proftake.py`: Stichproben. Zwei Threads mit höchster Priorität halten beide Hardware-Threads an und lesen die gesicherten Register aller anderen (nur lesen).
  Aufbau am Platz b: Register b+8n, LR +0x110, CTR +0x118, PC +0x120, MSR +0x128; davor Priorität, Stapel, Startfunktion. Liegt r1 im Kern, schläft der Thread.
- `src/abw.py`: schaltet Wörter alle 1,5 s in wechselnder Reihenfolge um, Genauigkeit etwa 0,1 bis 0,15 ms. Einzelne Messungen streuen um 2 ms, weil sich die Szene ändert.
- `src/allab.py runden [elf] [teile]`: die neuen Teile gemeinsam an und aus. `src/act.py runden`: stehen, schießen, laufen, drehen.
- `src/partpic.py name`, `src/partcmp.py name`: Standbild im Pausenmenü, neu gegen Original. Nur gleichartige Bilder vergleichen (Menü schon gezeichnet oder nicht). Abweichung höchstens 2 von 255 Stufen.
- Prüfen im Spiel: Die Testfassung rechnet neue und alte Funktion, zählt Unterschiede und gibt das Ergebnis der alten zurück (Licht 7574 Figuren, Sichttests 2,1 Millionen, Sichtfenster 1,1 Millionen, je 0 Fehler).
- `src/zpic.py name [teile]`: wie partpic, aber mit voller Menge im Bild und auch mit umgeschalteter Figurenzeichnung (fig über die Grenze 0x2552460: 0x379b00 neu, 0x379a80 alt).
- `src/zpicn.py name blick [n]`: n Bilder alt/neu im Wechsel in EINER Pause, trennt so Bewegung im Bild von echten Unterschieden. Das erste Bild nach dem Pausieren kann noch Restbewegung haben.
- `src/crowdbase.py [runden]`: Horde abwechselnd ohne und mit Dauerfeuer, je 3 s. `src/spewait.py fire`: worauf der Hauptthread wartet und was die SPEs dabei tun. `src/syswait.py name...`: Systemaufrufe des Hauptthreads. `src/incl.py fn,fn name...`: Zeit samt Unteraufrufen je Thread.
- `src/new17.py load|on|off teile`: neue Teile im laufenden Spiel nachladen. prio.S nie mit `code` ausschalten, während Threads warten (erst 18528 zurück, dann 1875c), besser über das Wort 0x2c98ae0.
- Werkzeuge mit Stichproben brauchen die passende Fassung: `BUILD=bo3zm17l` (oder bo3zm16l, bo3zm0l).
- `src/crowd.py`, `src/crab.py runden feuer teile...`: feste Szene mit endlosen Zombies, Teile im Wechsel. In der Menge streut es stärker, 24 bis 60 Runden nötig.
- `src/mgburst.py`, `src/profdiff.py`, `src/order.py`, `src/awake.py`, `src/ppujobs.py`: Stichproben in dieser Szene und ihre Auswertung (Schritte in Programmfolge, Belegung der Threads, Jobs).
- Nie außerhalb des Startbereichs teleportieren (z. B. 1893/-5061): Die Spielfigur stirbt und das Match ist zu Ende.
- `src/play.sh in.elf name "Ordnertitel"` baut die Fassung ohne Messwerkzeug.
- `src/benchab.py runden "name=befehl,befehl" ...`: die vier Teile von bench.py, alle zwei Sekunden umgeschaltet, im selben Match. Für Unterschiede unter 1 FPS, denn zwei Läufe von `bench.py` streuen von Match zu Match um etwa 1 FPS. Zwei oder vier Varianten nehmen.
- `src/statab.py runden feuer "name=befehl" ...`: dasselbe in der Horde, ohne (0) oder mit (1) Dauerfeuer.
- `src/pausab.py [fire] stellen runden "name=befehl" ...`: friert die Szene mit dem Pausenmenü ein (acht feste Stellen und Blicke) und schaltet um. Zeigt nur den Grafikchip, streut dafür nur um 0,05 bis 0,2 ms. `src/pausgpu.py stelle runden "name=befehl" ... [now] [stay]`: dasselbe je Zeichenschritt.
- Schalter in Version 19: kurze Programme `code dc8404 0|1`, Registerregel `code dc8418 0|8`, kleinstes Programm `code dc8408 1e`.
- `src/playtest.py start|hooks`: prüft die saubere Fassung ohne Messwerkzeug (startet BO3 und vergleicht die geänderten Stellen im Speicher).
- Große Abzüge (`tee_dump.bin`) nur über HTTP holen, webMANs FTP bricht nach 512 KB ab (`ps3.py` macht das von selbst).
- `src/onehit.py weapon name`: ein einzelner Zombie und eine Waffe. `src/hitpair.py runden name [0|1|pred]`: Feuer und Pause in derselben Annäherung, 1 schaltet den Teil stat um, pred die Abkürzung aus Version 17 gegen die eingebaute.
  `src/predfire.py`, `src/predhit.py`, `src/predab.py`: wie oft die Abkürzung hält und was sie bringt. `src/zkill.py`: vom einzelnen Zombie direkt in Runde 20.
- `src/startloop.py n [sekunden]`: n frische Starts bis ins Match und zurück. Version 18: 3 von 3 gut, Version 19: 3 von 3 gut (2026-12-30, dazu ein Start davor). Insgesamt bisher ein ungeklärter Hänger in rund 17 Starts.
- `src/hang.py`: Das Spiel antwortet nicht mehr? Zuerst das hier (nur lesend), dann erst beenden. Danach die Konsole geordnet mit `/restart.ps3` neu starten: `/xmb.ps3$exit` auf ein stehendes Spiel ließ sie abstürzen.
  Nach dem Neustart `src/leftstart.py` (Auswahl zurück auf das Spiel).
- 2026-12-30, 07:10: Das XMB selbst stand (Uhr im Bild blieb bei 7:10, virtuelle Tasten ohne Wirkung), kurz nach dem Hochladen der EBOOT und dem Bildschirmfoto. webMAN antwortete noch.
  `/restart.ps3` nahm nur webMAN weg, die Konsole startete nicht neu. Zurückgesetzt hat sie erst der Target Manager (`ps3run -t <Name> -r0`, eigener Eintrag, danach gelöscht).
  Danach lief nur `sys_init_osd` und kein `vsh.self` (XMB). Entweder die Frage nach der Dateisystem-Prüfung oder der Debugger-Modus, geklärt ist es nicht: Laut Anleitung (TM_PS3-E.pdf, „Changing the reset mode“) setzt ein anderes Programm
  beim Reset seine eigenen Startwerte. Falls es je wieder nötig ist, den Modus mitgeben: `-b 11 -m 11` (System Software Mode, siehe ps3tmapi.h). Besser: TEE bitten, die Konsole von Hand neu zu starten.
  Zweimal X über webMAN gedrückt, ohne das Bild zu sehen, dann um 07:35 vom Netz. Nichts blind drücken, vorher `xmbshot()` ansehen.
- **2026-12-30, 17:03, geklärt:** Es war der Startmodus. Ein Zurücksetzen über den Target Manager mit `-r0` stellt ihn dauerhaft auf „Debugger“ (gelesen: boot ...7e, Bits 11 = 10). Dann startet die Konsole bei jedem Neustart ohne XMB:
  webMAN antwortet, zeigt aber kein „(XMB)“ und zwei fast gleiche Zeiten („läuft seit“ wie im Spiel), `sys_init_osd` bleibt laufen, `xmbshot()` liefert nur das alte Bild. Der lange Druck auf den Einschalter (bis zum zweiten Piepen) überbrückt das nur einmal, deshalb kam es beim nächsten `/restart.ps3` wieder.
  Lesen: `src/tm/bootmode.exe <IP> read`. Zurück auf Systemsoftware: `src/tm/bootmode.exe <IP> system` (sanfter Neustart mit boot 11, Maske 11; fremde Einträge im Target Manager bleiben unberührt). Danach fragt die PS3 meist nach der Dateisystem-Prüfung (mit `xmbshot()` ansehen, X, dauert unter einer Minute).
- 2026-12-30, 08:20: TEE hat sie von Hand neu gestartet und sah nichts, weil am Fernseher der falsche HDMI-Eingang gewählt war. Mein Rat mit dem zweiten Piepen hat dazu die Bildausgabe zurückgesetzt (AV, 576 Zeilen, Frage nach HDMI), TEE hat sie wieder auf 1080p gestellt.
  Bei „kein Bild“ also zuerst nach Eingang und Kabel fragen und mit `xmbshot()` nachsehen, was die Konsole anzeigt. Bildgröße 675x540 heißt 576 Zeilen, 960x540 heißt 1080.
  Seit dem Einfrieren warten `autorun.py`, `playtest.py` und die Abläufe (`chain18c.sh`) 12 bis 14 s zwischen Hochladen, Bildschirmfoto und Tastendruck.
- **Plätze der nachgeladenen Werkzeuge stehen nur noch in `src/ldfile.py`** und werden gegen die fertige Datei (BUILD) geprüft. Zweimal stand das Spiel, weil ein Werkzeug in den Daten eines anderen lag.
  Die Messfassung belegt mehr als der Patch: Code bis dcc2e0, Daten bis 2c96340.
- Kernstapel und Threadnummern gelten nur für einen Spielstart. Das Messprogramm liest sie deshalb jedes Mal neu und prüft sie vor dem Benutzen, sonst bleibt die Konsole stehen.

## Programmcode dicht anordnen (seit 2026-12-30, Werkzeuge in src/layout)

- Befund (`src/icache.py k1 main` usw., Horde mit Dauerfeuer, 700/850, frische Messungen k1 = Feuer, k0 = ohne): Haupt-, Server- und Hilfsthread warten je Bild 4,5 + 5,4 + 2,0 ms nur auf den Programmcode selbst (erster Befehl einer neuen Zeile, einer Funktion, eines Sprungziels dauert 3 bis 6 mal so lang). Beruehrt werden 821 + 578 + 187 KB Code-Zeilen, der gemeinsame L2 hat 512 KB.
- Platz: Die SPE-Programme d15580..dc3600 (712 KB, nur Daten fuer die PPE) ziehen mit `layout/move.py` in den bisher leeren dritten Programmabschnitt ab 2ca0000 um (nur die lis-Worte der Anmeldungen aendern sich, Verschiebung ein Vielfaches von 0x10000). Auf der Konsole bewiesen: startet, Runde 20 gleich schnell, 308 KB Speicher frei (ohne den Abschnitt rechnerisch rund 1 MB, nicht gemessen). Ein Abschnitt hinter dem Programm taugt nicht fuer Code: Spruenge reichen nur 32 MB weit.
- `layout/relayout.py rein raus plan.json` kopiert ausgewaehlte Bereiche in den freien Raum; das alte Programm bleibt vollstaendig, jede Einsprungstelle bekommt `b Kopie`, Funktionszeiger (.opd) zeigen auf die Kopie. Beide Fassungen sind jederzeit gleichwertig. Muss als LETZTER Schritt auf der fertigen Datei laufen: `IN=... POST="layout/relayout.py plan.json" sh make.sh ...`. Schreibt daneben `.pre.elf` (vorher) und `.map.json` (Zuordnung neu -> alt) und prueft sich mit `layout/quick.py` selbst.
- Im Text liegen Konstanten zwischen und hinter den Funktionen (Gleitkommazahlen, Tabellen): nie mitkopieren, nur Erreichbares.
- Umschalten im laufenden Spiel: `layout/switch.py fertig.elf map.json upload`, dann Plugin-Befehl `words 0` (alt) / `words 1` (dicht); beide Hardware-Threads gehoeren waehrenddessen dem Plugin. Vergleich: `statab.py 16 0 "alt=words 0" "neu=words 1"`.
- Plugin neu: `maps` (alle lesbaren Speicherbereiche), `snapall` (Inhalt aller Bereiche nach einem Bild, fuer den Nachbau am PC).
- **Ergebnis: kein Gewinn, kommt nicht in Version 20.** Dichter Bau B (682 KB, 94 bis 99 % der Rechenzeit, Zeilen fuer 90 % der Zeit 2849 -> 2227, 4-KB-Seiten 302 -> 104) gegen den alten Code in derselben Szene: ohne Feuer 20,07 gegen 20,11 ms (+0,04 +- 0,24), mit Dauerfeuer 24,07 gegen 24,23 ms (+0,17 +- 0,34). Das Umschalten greift (`layout/abprof.py`: 83 % der wachen Zeit des Hauptthreads im neuen Bereich), die wache Zeit faellt trotzdem nicht.
- Grund (`layout/branchcost.py`, `layout/coldline.py`, `layout/callkind.py`): Der erste Befehl einer Funktion dauert 13- bis 19-mal so lang wie ein einfacher Befehl desselben Blocks, Sprungziele 3- bis 6-mal, Ruecksprungstellen 3,5- bis 4-mal, egal wie dicht der Code liegt. Der groesste Teil des vermeintlichen Wartens auf Code sind also die Spruenge selbst. Eine Codezeile, die nur einmal je Bild laeuft, kostet rund 110 ns.
- Umschalten seit 16:31 seitenweise (`words n` schreibt alle Worte einer 4-KB-Seite in einem Zug).
- **Falle:** In der Messfassung zm19s stehen bei d15600 und d65600 noch zwei Stummel aus `seg.py` (16dee0 und 328340 laufen darueber). Als das Laden sie um 16:44 ueberschrieb, stand das Spiel. Freier Raum fuer Versuche dort: d16000 bis d65600 und ab d65680.
- **Bau C (`layout/tight.py`, Plan `build/wf1/heat/plan_tight.json`, dazu 14045 Aufrufe im alten Code direkt in die Kopie): 0,61 +- 0,12 ms LANGSAMER** (ohne Feuer 20,41 gegen 21,01 ms, 36 Wechsel, 17:44). Vorausladen mit eingestreuten Hinweisen an 342 Stellen im fremden Code: ebenfalls langsamer (+0,19 +- 0,08 ohne, +0,33 +- 0,27 mit Feuer). Damit ist das Thema erledigt: Gewinn bringt nur, weniger zu rechnen, und Vorausladen nur innerhalb neu geschriebener Schleifen.

## Prozessor, zweite Runde (2026-12-30 abends, Teile für Version 20)

Messfassung `Zombies 19 Abschnitt` (zm19s), 700/850, volle Horde Runde 20, Umschalten in derselben Szene (`statab.py`). Quellen `build/wf1/scene/`, Laden mit `src/partlive.py build/live/scene.json upload`, dann `words 5`.

| Teil | Stellen | Was | ohne Feuer |
|---|---|---|---|
| post | e44ac, 8e240, e2e50 | Arbeit nach den SPE-Aufträgen der Figuren: 847 von 872 Objekten haben nichts zu tun, das erkennt jetzt ein kurzer Vorlauf | -0,52 +- 0,16 ms |
| anim | 16b87c | Animationszeit: Bäume, die stillstehen, werden übersprungen (65 statt 655 Objekte) | -0,58 +- 0,22 |
| texr | 43834c, 438350 | Texturrunde: vier Teile auf einmal statt einzelner Bits | -0,42 +- 0,22 |
| area | 1939b8, 122e70 | Boxfragen: erst der billige Boxtest, dann der teure Inhalt | -0,41 +- 0,27 |
| copy | neun Kopierschleifen | wortweise Schleifen mit Vektoren | -0,31 +- 0,08 |
| clear, body | 953c50; e31a0, b3f98 | Speicher leeren, Körperteile | nichts (+0,01 / +0,04) |
| alle | | | -1,71 +- 0,22 und -1,34 +- 0,16 |

Mit Dauerfeuer alle zusammen: 23,99 -> 22,35 ms = **-1,64 +- 0,24 ms (41,7 -> 44,8 FPS)**. Gegenprobe mit Stichproben (`layout/abprof.py`, neun Wechsel): 22,67 -> 20,78 ms, Hauptthread wach 20,33 -> 18,12 ms.
Ton-Teile (`build/live/sound.json`: mix, mset, snd): mit Feuer -0,04 +- 0,39, ohne -0,13 +- 0,06 ms, klein und harmlos.

- **Wer rechnet wirklich** (`src/coocc.py`, k0): Beide Hardware-Threads sind 90 bis 92 % der Zeit belegt (nur 1,6 + 2 x 0,2 ms je Bild frei). Der Server belegt den zweiten fast allein (19,6 von 22,1 ms). Der Helfer ist 11,3 ms „wach“, rechnet davon aber nur 2,5 ms: Ton 0,97, Anzeige 0,86; den Rest wartet er auf einen freien Hardware-Thread. Deshalb rechnet der Hauptthread 4,2 ms je Bild Aufträge selbst, und deshalb hilft jede Ersparnis im Server auch dem Bild.
- Der Hauptthread schläft je Bild 2,7 ms (ohne Feuer): 0,73 Physik (5934ec, zwei SPE-Aufträge, nur wenn Trümmer da sind), 0,55 auf den Anzeige-Auftrag d1de8 am Ende des Bildes (1e3e48; der Helfer hat ihn angefangen und kam nicht dran), 0,26 Kontroller, Rest Zeichenlisten. Mit Feuer zusätzlich 0,71 bei 3e8240.
- Obergrenzen-Versuch (Server oder Ton ganz weglassen) taugt nicht: Das Spiel wartet dann und wird langsamer.
- Physik (Bullet, 6753ac): ohne Trümmer 3270 Befehle, nichts zu holen.

### Weitere Gruppen und alles zusammen (2026-12-30, 18:24 bis 19:04, 700/850, volle Horde)

| Satz | ohne Feuer | Dauerfeuer |
|---|---|---|
| ready1: scene (texr berichtigt) + leaf_draw box/cell + leaf_trace box/start + nopool | 19,97 -> 18,66 ms (-1,30 +- 0,13) | 24,19 -> 22,72 (-1,47 +- 0,21) |
| dazu Physik-Auftraege vorn (Datenwoerter e13894, e138c4 = 00e46850) | -0,16 +- 0,08 | -0,60 +- 0,24 |
| ready2: dazu leaf_draw bsp/sort/clip, leaf_trace anim/mark, leaf_fig | 20,23 -> 18,52 (-1,71 +- 0,13) | 24,05 -> 22,26 (-1,79 +- 0,31) |
| **all4: alle 52 Teile** (dazu server, leaf_srv, leaf_hud, leaf_sys, fire, script; texprio/texuse statt texr) | **19,81 -> 17,43 (-2,38 +- 0,16), 50,5 -> 57,4 FPS** | **23,14 -> 20,03 (-3,10 +- 0,24), 43,2 -> 49,9 FPS** |
| all4 ohne server / leaf_srv / script / fire | 0,00 / +0,05 / +0,36 / - | +1,10 +- 0,26 / +0,93 +- 0,18 / +0,81 +- 0,15 / +0,49 +- 0,16 |

- Ohne Feuer liegt all4 so nah an der Grenze von 60 Bildern (16,7 ms), dass sich einzelne Teile dort nicht mehr unterscheiden lassen. Weiter messen also mit Feuer.
- Was im Server gespart wird, zaehlt am meisten (server und leaf_srv zusammen rund 2 ms je Bild mit Feuer, im Rechenmodell nur 2 ms Serverzeit).
- Bildvergleich im eingefrorenen Spiel (`src/picab.py`), alt gegen neu mit allen 52 Teilen, Szenen 0, 1, 2: hoechstens 2 Bildpunkte weichen um mehr als 8 von 255 ab, genauso viel wie alt gegen alt. Bilder vor und nach dem Zeichnen des Menues bilden eigene Gruppen.
- Nicht uebernommen: `fill` (-0,23 +- 0,28, mit den anderen nichts), Auftragsgruppe e0cf40 nach vorn (nichts), dichte Anordnung des Programms (B nichts, C +0,61 +- 0,12), Vorausladen ueber Spruenge (+0,19 +- 0,08), Weglassen als Obergrenzen-Versuch.
- Pruefung am PC: `build/wf1/lead/allpic.py config snap both 1` (ein ganzes Bild und ein ganzer Server-Durchgang, alter gegen neuen Code, ganzer Speicher verglichen), fuer fertige Programme `allelf.py`. all4: Hauptthread -28,3 % / -24,3 % Befehle, Server -24,2 %.
- Ein Gegenpruefer fand im ersten `texr` einen echten Fehler (Absturz bei Netznummern 0 bis 30), bevor es in eine Fassung kam; berichtigt. `texprio` las Woerter zweimal (Wettlauf mit dem Helfer), berichtigt.

### Alle 72 Teile, beide Takte (2026-12-30, 19:45 bis 20:00)

| Satz | Takt | ohne Feuer | Dauerfeuer |
|---|---|---|---|
| all6 (72 Teile, dazu fire eingeschaltet, render loops/ent, move, leaf_mem) | 700/850 | 19,55 -> 17,38 ms (-2,18 +- 0,17), 51,1 -> 57,5 FPS | 23,13 -> 19,92 ms (-3,20 +- 0,23), 43,2 -> 50,2 FPS |
| all5 (53 Teile) | 500/650 | 23,50 gegen 23,53 ms | 23,96 gegen 23,88 ms (+-0,43) |

- Bei 500/650 bringen die Prozessorteile nichts mehr: Dort rechnet der Grafikchip 23,3 ms je Bild ohne eine einzige Pause. Bei 700/850 ist er mit Feuer seit all4 ebenfalls die Grenze (19,3 ms Arbeit je Bild).
- Deshalb zeigen die juengsten Teile einzeln nichts: ohne render -0,19 +- 0,27 / +0,10 +- 0,09, ohne move -0,04 +- 0,23 / -0,01 +- 0,09, ohne leaf_mem +0,17 +- 0,24, ohne fire +0,04 +- 0,22 (mit / ohne Feuer).
- Reine Prozessorzeit ohne Chipgrenze misst man mit `clip 1 8 8` (Schritt 1 = alles Raeumliche, Fenster 8x8, nur noch Eckpunktarbeit), zurueck mit `clip 0 0 0`.

### Rechenzeit des Grafikchips je Schritt (`src/crowdgpu.py`, Version 19 ohne neue Teile, volle Horde, ms je Bild, ohne Feuer / Dauerfeuer)

| Schritt | 700/850 | 500/650 |
|---|---|---|
| Figuren (15) | 4,07 / 2,56 | rund 5,5 / - |
| leuchtende Effekte (36) | 1,33 / 3,35 | 1,57 / 3,41 |
| Sonnenschatten (8) | 2,26 / 2,73 | 1,84 / 2,69 |
| Waende (17) | 1,95 / 2,59 | 2,81 / 3,65 |
| Nachbearbeitung (45) | 2,27 / 2,35 | 3,22 / 3,29 |
| feste Modelle (16) | 1,36 / 1,74 | 1,94 / 2,15 |
| Tiefe (11, 12) | 0,97 / 1,06 | 1,27 / 1,32 |
| Durchsichtiges (31) | 0,73 / 0,92 | 1,09 / 1,42 |
| Waende mit Lichtkarte (18) | 0,62 / 0,65 | 0,76 / 0,83 |
| Lampenschatten (9) | 0,54 / 0,55 | 0,69 / 0,73 |
| Waffe (14) | 0,51 / 0,50 | 0,73 / 0,72 |
| Anzeige | 0,49 / 0,66 | 0,64 / 0,71 |
| Kopie der Szene (23) | 0,31 / 0,32 | 0,42 |
| **Arbeit des Chips** | 17,02 / 19,27 | 23,29 / 25,40 |

- Rund 600.000 Dreiecke je Bild: Sonnenschatten 180.000, Tiefe 120.000, Figuren 130.000, feste Modelle 62.000.
- Die beleuchteten Pixelprogramme haben rund 100 Befehle und 5 bis 8 Texturen; an Waenden rund 109 Takte je Pixel.
- Nachbearbeitung = 15 Durchgaenge: 320x360, dreimal 320x180 (der dritte kopiert nur zurueck), helle Teile in 16 Bit, 160x90, dreimal 80x45, dreimal 160x90, Farbtafel 32x1024, Farbkorrektur 960x720 (31dc980), Kantenglaettung 960x720 (31c7840), Vergroesserung auf 1280x1080 (31dbc00).

### Wohin die Zeit des Grafikchips wirklich geht (2026-12-30 abends, Nachrechner `build/wf2/sim`, vollständige Aufnahmen frame2 ruhig / frame3 mit Feuer, `src/tstamp.py`)
- **Einbruch beim Schießen = Schritt 36 (Effekte): 1,70 ms ruhig, 7,19 ms unter Feuer.** Alle anderen Schritte zusammen ändern sich kaum (3D-Bild 22,2 gegen 27,8 ms). Ein einziges Programm (effect_simple, 37 Befehle, rund 20 Takte je Pixel) rechnet 3,6 von 4,27 Millionen Pixeln, 80 % der geschriebenen Pixel ändern nichts (Deckkraft 0).
- Ruhige Horde: 5371 von 7177 Zeichenaufrufen könnten wegfallen, und das Bild bliebe Bit für Bit gleich (`sim/perfect.py`): Schatten 2695 -> 277 Aufrufe, Tiefe 2428 -> 864, Figuren 586 -> 79, feste Modelle 185 -> 105.
- Figuren (Schritt 15): das Spiel prüft nur die ganze Figur. Einzelne Flächen (Kopf, Rumpf, Hose) von Zombies neben und hinter dem Spieler werden gezeichnet, obwohl sie ganz außerhalb des Bildes liegen: rund die Hälfte aller Eckpunkte.
- Alle Eckpunktdaten von Schatten, Tiefe, Figuren und Modellen liegen im Hauptspeicher. Zeit je Eckpunkt: nur Ort (8 Byte) 3,6 Takte, Modelle (4,4 Daten, 10,5 Ausgänge) 13, Figuren (5,5 / 10,2) 18. 30 % kürzere Eckpunktprogramme brachten bei den Figuren nur 3 %: die Zahl der Befehle ist dort nicht die Grenze.
- Alle 195 neu geschriebenen Eckpunktprogramme zugleich: -0,45 +- 0,09 ms im Mittel über drei Szenen (500/650), davon 0,48 beim Regen (101 -> 18 Befehle); Bild auf der Konsole ohne sichtbaren Unterschied.

### Was ein Pixelbefehl kostet (2026-12-30, `src/fpbench.py`, `build/wf2/fpopt/bench2.py`, Tabelle `build/wf2/fpbench.txt`)
Testprogramme ersetzen im eingefrorenen Spiel das Programm der Kantenglaettung (960x720 Pixel); gemessen wird mit den Zeitstempeln, die der Chip selbst vor und nach dem Schritt schreibt (Streuung 0,003 ms = 0,05 Takte je Pixel). Ein Takt je Pixel = 0,0576 ms bei 500 MHz.
- Entscheidend ist, wie viele verschiedene volle Register ein Befehlspaar liest: bis zwei = 1 Takt fuer beide Befehle (MUL, ADD, MOV, DP3, DP4, MIN, SLT, MAD mit eingebauter Zahl), drei oder vier = 2 Takte (jedes MAD mit drei Registern), sechs = 4 Takte.
- Zwei 16-Bit-Haelften (H4, H5) liegen in einem vollen Register (R2) und zaehlen als eins. Halbe Register dicht gepackt koennen MADs also doppelt so schnell machen.
- Eine Textur kostet rund 1 Takt und versteckt sich nicht hinter einem MAD mit drei Registern. MUL und NRM (16 Bit) laufen zusammen in 1 Takt. DIVSQ, DIV, NRM, RCP, RSQ, EX2, LG2, FRC, FLR, SIN je 1 Takt, RCP und EX2 abwechselnd zusammen 1.
- Ein interpolierter Eingang (TEX0..) kostet je Lesen einen eigenen Takt.
- Abhaengige Textur (Ort aus einem Register): 6 Takte, wenn die Orte weit auseinanderliegen.

### Preisliste des Grafikchips (2026-12-30, 21:00 bis 22:05, 500/650, stehende Horde, Zeitstempel des Chips, Streuung 0,001 bis 0,005 ms)
- Werkzeug `build/wf2/mem/stepts.py szene runden "name=befehle" ... [now] [stay]`: Zeit je Schritt nach den Zeitstempeln des Chips, erste Variante = Bezug. `src/freeze.py szene [fire] | off` haelt das Bild an, auch mitten im Dauerfeuer. Ergebnisse sammelt `src/collect.py` in `build/wf2/*.txt`.
- Aufteilung des Bildes (24,5 ms ruhig, `build/wf2/mem/cull.txt`): rund 10,9 ms gehen fuer Indizes, Ecken und Dreiecke drauf (Figuren 4,17, Schatten 2,3, feste Modelle 1,5, Tiefe 1,28, Regen 0,6), 6,9 ms fuer Pixel der Szene, 3,2 ms fuer die Nachbearbeitung.
- Verdeckte Pixel: die Tiefenpruefung des Chips arbeitet fast perfekt (schattierte zu sichtbaren Pixeln 0,93 bis 1,11). Dort ist nichts zu holen.
- Eckpunktprogramme (`build/wf2/vpbench.txt`, `vpcost.txt`): ein Befehl = 1 Takt je Ecke auf 8 Einheiten; liest der naechste Befehl das Ergebnis von MAD ADD DP3 DPH DP4 FRC RCP RSQ EX2 LG2 SIN ARL, kostet er einen Takt mehr. MUL MOV MAX SLT SSG nicht. Mehr Register, Konstanten, Eingaben, Ausgaben kosten nichts. 16 abhaengige Befehle mehr: Sonne +1,88, Tiefe +1,28, Figuren +0,92 ms.
- Dreiecke: etwa 5 Takte je Dreieck in den reinen Tiefenschritten; ein Index eines leeren Dreiecks 0,7 bis 1 Takt. Zusammengefasste Ecken (halb so viele Umrechnungen) bringen dort nur 7 %.
- Zeichnungen zusammenfassen bringt nichts (0,00 bis -0,01 ms, `steps_welt.txt`). Ein Pixelzaehler kostet 95 Takte, eine Bedingung 20.
- Zaehler und Bedingungen nur fuer Zeichnungen ab n Dreiecken (`steps_grenze.txt`): g4 -0,20 ms, g12 -0,19, g511 -0,12. Der Gewinn liegt allein im Tiefenschritt.
- Pixelprogramme (`fpbench.txt`): bis zu vier Befehle je Takt, hoechstens zwei verschiedene volle Register je Takt gelesen, TEX und NRM belegen die erste Einheit. Was jedes der 40 haeufigsten Programme im Bild kostet: `fpcost.txt` (alle zusammen 4,9 ms; Waende lit_spec#60c064b3 1,08, Boden micro_tile_blend#f6824ea0 0,66, #68540b3a 0,56).
- Vollbildprogramme (`build/wf2/post/res/forms.json`): Kantenglaettung 1,148 -> 0,986 ms, Farbkorrektur 0,753 -> 0,695 ms mit eigenen Programmen und 8 Registern; mehr Register = schneller.

### Umgeschriebene Eckpunktprogramme (`build/wf2/vp`, Teil `part_vpregen.json`, Messung `vplive.py` 21:52)
Der Teil schreibt beim Laden einer Karte 195 Eckpunktprogramme um (unnoetige Befehle weg, Reihenfolge ohne Wartetakte, Figuren und Regen eigene Rechenwege). Ganzes Bild 24,56 -> 23,29 ms (-1,27): Figuren -0,64, Regen -0,40, feste Modelle -0,12, Waffe -0,05, Schatten -0,05. Kein Schritt wird langsamer.

### Durchsichtige Effekte unter Dauerfeuer (Schritt 36 EMISSIVE_FX; 2026-12-30, 21:55 bis 22:36, eingefrorene Szene 0 mitten im Feuer der Death Machine)
- Der Einbruch beim Schiessen kommt am Chip fast nur von diesem Schritt: 1,7 ms ruhig, 3 bis 9 ms im Feuer (je nach Augenblick; 4,1 Mio. Pixel, davon 80 % ganz durchsichtig).
- Eigene, kuerzere Programme (`build/wf2/fx`, Teil `part_fxp.json`): Schritt 36 8,956 -> 7,169 ms (-1,79 +- 0,02), ganzes Bild 30,96 -> 29,23 ms.
- Dabei gefundener Fehler: Blutbilder, die durch die Kameraebene gehen, haben dort eine negative eigene Tiefe. Das alte Programm schneidet sie ab, die neue Formel (z - d) / (z * d) wurde bei zwei negativen Werten positiv, das Blut lag dann als Schleier auf einer Hauswand. Repariert (Betrag im Nenner, kostet nichts).
- Alphatest "groesser 0" fuer alle Effekte (`build/wf2/lead/atest.py`, ein Bit in den Zustandswoertern der Materialien): 5,731 -> 5,739 ms, also nichts. Gegenprobe mit ">= 128": das Bild aendert sich stark (107 000 Pixel), die Zeit nicht. Mischeinheiten und Farbspeicher bremsen hier also nicht; es zaehlen nur Pixel, die durch das Programm laufen.
- Daraus folgt: Raender der Effektbilder, in denen nichts zu sehen ist, gar nicht erst zeichnen (Agent mem, `build/wf2/mem/trim1.py`: -21 % Pixel mit engeren Rechtecken, mit freien Ecken vielleicht -35 bis -50 %).

### Preis der Effektprogramme in Teilen (2026-12-30, 23:04, eingefrorenes Dauerfeuer, Schritt 36 = 7,146 ms mit den Programmen des Spiels)
- Dreiecke + Mischen + ein Bild lesen: 1,16 ms. Zweites Bild dazu: +0,53. Tiefenkopie lesen: +0,69 (mit oder ohne Bild gleich). Alles andere ist Rechnen im Pixelprogramm.
- Eigene Programme mit Merkmalen je Material (y = weisse Maske, z = ein Bild genuegt): -2,26 ms. Zusaetzlich ohne weiche Kante, wo sie nichts bewirkt: -3,46 ms. Deshalb Merkmale JE ZEICHNUNG (Agent fx, `build/wf2/fx/pd`).
- Gegenpruefer attack_fx fand in der ersten Fassung fuenf Fehler, sichtbar waere gewesen: leuchtende Schweife mit wechselnder Farbe (COL0 mit 8 Bit statt TEX7). Seine Fassung zaehlt: `build/wf2/attack_fx/part/part_fxp.json`. Ruhige Horde: Schritt 36 1,772 -> 1,233 ms, Bilder gleich.

### Eigene Dreieckslisten der Zombies (Agent order, `build/wf2/order/part`, gemessen 23:11 bis 23:20)
- Jeder Knochen-Job (r_model_skin) merkt sich seine Figur; steht die Kamera des Bildes fest, schreiben 1 bis 3 Zusatzjobs derselben SPE-Programme eigene Indexlisten ohne Dreiecke ausserhalb des Bildes und ohne Rueckseiten. Der Zeichen-Job (r_draw_lit) schreibt je Flaeche nur noch einen CALL auf fertige Befehle (oder auf ein RETURN, wenn nichts uebrig ist).
- Chip, eingefroren ruhig: Schritt 15 (Figuren) 5,590 -> 3,656 ms, Schritt 14 (Arme) -0,096, ganzes Bild 24,63 -> 22,60 ms. Dauerfeuer: 24,03 -> 22,83 ms. Im laufenden Spiel (500/650): 23,12 -> 21,17 ms (43,3 -> 47,2 FPS), mit Feuer -0,9 +- 0,5 ms.
- Ein, zwei oder drei Zusatzjobs machen keinen Unterschied, weil 39 % der Figuren erst nach der Kamera fertig werden und ihre Liste gleich selbst schreiben.
- Bilder alt/neu: kein Pixel weicht um mehr als 7 von 255 ab (alt/alt genauso).

### Zaehler fuer bewegliche Modelle: GREATER gegen GREATER OR EQUAL
Der Tiefenschritt zeichnet mit "groesser", der Lichtschritt mit "groesser oder gleich". Eine Flaeche, die genau auf einer anderen liegt (dasselbe Modell mit zweitem Material, aufgesetzte Platte), zaehlt im Tiefenschritt 0 Pixel und waere mit einem Pixelzaehler verschwunden. Gefunden vom Gegenpruefer attack_cond, berichtigt in `build/wf2/attack_cond/count2.S` (zaehlen mit "groesser oder gleich", nur Flaechen mit gewoehnlichem Zustand).

### Leere Raender der Effektbilder weglassen (Agent mem, `build/wf2/mem/trim`, gemessen 23:28 bis 23:36)
- Beim Kartenladen sieht ein Teil (Haken 42ff70) die Bilder der Effekte durch und merkt sich je Bildfeld, wo ueberhaupt etwas zu sehen ist (2913 Elemente, 244 ms einmal je Karte). Der SPE-Job fx_draw_sprite_geo schneidet jedes Rechteck auf diesen Teil zu (270 Woerter), mit 3 Bildpunkten Rand.
- Eingefrorener harter Feuermoment: Schritt 36 11,018 -> 9,695 ms (-1,32), ganzes Bild 31,84 -> 30,53. Ruhig 1,964 -> 1,807 (-0,16). Bilder ruhig gleich (hoechstens 2 von 255), Feuer 166 Pixel ueber 2, 4 ueber 8.
- `freeze.py 0 fire=4.5` friert so lange neu ein, bis der Effektschritt mindestens 4,5 ms dauert: zufaellige Feuermomente liegen zwischen 1,4 und 11 ms.

### Bewegliche Modelle, die niemand sieht (Agenten sim und attack_cond, `build/wf2/attack_cond/live_a.json`, gemessen 23:46 bis 23:52)
- Der Tiefenschritt zaehlt die sichtbaren Pixel jeder beweglichen Flaeche, der Lichtschritt laesst Flaechen mit 0 aus (181 von 200 Zeichnungen ruhig, 147 von 199 im Feuer). Dazu im Tiefenschritt die beweglichen Modelle vor den festen (`order`, zwei Woerter).
- Ruhig: Bild 26,19 -> 25,49 ms (-0,70, davon Schritt 15 -0,53, Schritt 16 -0,19). Feuer: 25,57 -> 24,83 (-0,74). Bilder alt/neu wie alt/alt.

### Merkmale je Zeichnung fuer die Effektprogramme: bisher ohne Wirkung
- Eingefrorenes Feuer, Schritt 36 = 5,171 ms: Merkmale je Material -1,434 +- 0,002, je Zeichnung ebenfalls -1,434 +- 0,003. Die Merkmale kommen im laufenden Spiel offenbar nicht bei den Programmen an; Agent fx sucht den Grund.

### Version 20, nur die Prozessorteile, auf der Konsole (22:40 bis 22:50)
- 700/850: ruhige Horde 51,2 -> 59,4 FPS, Dauerfeuer 38,3 -> 45,0. 500/650: ruhig 43,2 -> 45,2, Feuer 36,1 -> 40,6 (dort bremst der Grafikchip).
- Frischer Start, Menue, Kartenstart, Runde 20 ohne Fehler; freier Spielspeicher der Messfassung 180 KB von 205 824 KB.

### Speicher des PCs bei vielen Agenten
`import numpy` reserviert je Prozess 520 MB (Puffer von OpenBLAS); mit `OPENBLAS_NUM_THREADS=1` sind es 17 MB. `src/memguard.ps1` beendet eigene Python-Prozesse ueber 2000 MB (23:44: `jobrun.py` hatte 6,9 GB, der PC noch 0,5 GB frei).

### Gekuerzte Wandprogramme: erste Fassung war langsamer (22:00 bis 22:22)
- 93 von 130 Vorlagen der Karte mit `fpopt` umgestellt (weniger Befehle, nach dem Rechenmodell 20 % schneller): ganzes Bild +1,55 ms LANGSAMER. Einzeln gemessen (`fpx.py each opt 40`, `fpcost.txt`): keine der 33 neuen Fassungen schneller, schlechteste +0,263 ms.
- Ursache: Das Modell der Durchgaenge war falsch. Der Chip fuellt einen Durchgang nur nach Einheiten auf und beginnt wegen eines dritten Registers keinen neuen, er zahlt dann einen zweiten Takt. Der Preis folgt eher aus den gelesenen BITS (rund 256 je Takt, halbe Register und Einzelwerte zaehlen wenig) als aus der Zahl der Register. EX2 LG2 SIN COS belegen immer den Skalarteil der Einheit 1. Messreihen `fpbench.txt` (bench2 bis bench9), `post/res/*.json`.
- Weg in den Patch ohne Spieldaten: "Rezepte" (`build/wf2/fpload/mkrec.py`): je neuem Befehl nur "alter Befehl Nummer k, anderes Register, andere Stelle", 0,5 KB je Programm, dazu Pruefsummen. Nur einzeln gemessene Gewinner kommen hinein.

### Alles zusammen: erster Start der Gesamtfassung (2026-12-31, 00:11 bis 00:23, Bau `bo3zmt33s`, 83 Teile, 1164 Stellen)
Frisch gestartet: Titel, Menue, Kartenstart, Runde 0, Runde 20 mit voller Horde liefen beim ersten Versuch. `src/newbase.sh log "Ordner" parts.json` macht den ganzen Wechsel samt Zaehlerpruefung (`v20check.py`) und Messung.

| `crowdbase.py 4`, volle Horde Runde 20 | Original | Version 19 | Gesamtfassung |
|---|---|---|---|
| 700/850 ohne Feuer | 38,8 FPS | 51,2 | **60,0** (16,7 ms, Grenze des Spiels) |
| 700/850 Dauerfeuer Death Machine | 28,6 | 38,3 | **46,2** (21,7 ms) |
| 500/650 ohne Feuer | 32,4 | 43,2 | **55,5** (18,0 ms) |
| 500/650 Dauerfeuer | 27,1 | 36,1 | **45,3** (22,1 ms) |

Beim Dauerfeuer liefern beide Takte fast dasselbe: dort bremst jetzt der Prozessor. Ohne Feuer fehlen dem Grafikchip bei 500/650 noch 1,4 ms bis 60 FPS.

### Kurze Dreieckslisten fuer die Schattenkarten (Agent shadow, `build/wf2/shadow/cut`, gemessen 23:58 bis 00:11)
- Alles, was stillsteht, bekommt fuer Sonne und Lampen Listen ohne Dreiecke, die keinen Punkt der Karte treffen oder dem Licht den Ruecken zeigen: 97.000 Dreiecke weniger. Bild 25,19 -> -0,36 ms (Sonne 1,835 -> -0,276, Lampen 0,518 -> -0,078), mit Feuer -0,34.
- Tiefenwerte alt gegen neu Bit fuer Bit gleich; ein einziges Paar wich in 2607 von 3,1 Millionen Werten ab. Wahrscheinlich zwoelf Kleinteile am Boden, die die Physik im letzten Bit bewegt (frame1 gegen frame2 ohne eigene Teile zeigt dieselben zwoelf).

### Neue Reihenfolgen der Wandprogramme und Spruenge (23:52 bis 00:02)
- 16 Programme in drei neuen Reihenfolgen (`fpopt/best_0001.txt`): keine schneller, teure +0,05 bis +0,23 ms langsamer. Das Rechenmodell taugt nicht, ab jetzt richtet der Chip selbst (`build/wf2/fpload/search.py`).
- `mem/brbench`: IF kostet 5 bis 5,5 Takte je Pixel und spart den Rest nur auf geschlossenen Flaechen ab etwa 64x64 Pixeln; KIL spart nichts.

### Was die Gegenpruefer gefunden haben (2026-12-30)
Jeder Teil geht an einen zweiten Agenten, der ihn am PC zu widerlegen versucht (Ersatzrechner `src/ppc`, zwei Speicherabbilder, zehntausende Zufallsfaelle, absichtlich eingebaute Fehler als Gegenprobe).
- `texr`: Absturz bei Netznummern 0 bis 30. Nicht verwendet, ersetzt durch texprio/texuse.
- `texprio`: Woerter zweimal gelesen (Wettlauf mit dem Helfer-Thread). Berichtigt.
- `scene` post/anim: nur unter einer Bedingung richtig (Skript aendert den naechsten Eintrag; Geschwindigkeiten ab 2^20). Berichtigt.
- `leaf_fig` parts/loop1/loop4: falsche Adresse bei negativen Sorten und Elternnummer ffff. Berichtigt.
- `server` anim: letztes Bit bei einem von 16,8 Millionen Werten. Berichtigt.
- `fire` pose: Wettlauf beim Merken der Knochen. Berichtigt; Eintrag "final" haette Tabellen ueber den Code geschrieben. Entfernt.
- `script` gsl: Ruecksprung mitten in eine alte Funktion ueber ein Register, fuer den Nachuebersetzer unsichtbar. Jetzt ein gewoehnlicher Sprung.
- `sound` snd: Umschalten im laufenden Spiel konnte abstuerzen, die feste Fassung ist richtig. Berichtigte Fassung in `build/wf1/attack_sound`.
- `leaf_srv`: alle neun Teile richtig. `leaf_mem`: memset, dist, mad, quat, norm bringen nichts und bleiben draussen.
- `leaf_mem` snap_server/snap_client: haetten die Konsole bei JEDEM Kartenstart angehalten (der Zaehler 'je gemachte Eintraege' beginnt bei -728, wurde ohne Vorzeichen gelesen). In einem laufenden Spiel nicht zu sehen, deshalb vor jedem Einbau: Zahlen, die am Anfang negativ sind, mitpruefen. Berichtigt in `build/wf1/attack_leaf_mem/new`. Die Fassungen zm_t20 bis zm_t22 und all4 bis all8 enthalten den Fehler: nie damit eine Karte starten.
- `render` loops: Wortnummer ohne Vorzeichen, Halt nach einem Kartenwechsel moeglich (letzte Karte ohne Sonne, neue mit). Berichtigt in `build/wf1/attack_render/new`.
- `fire` pose: Modell an gleicher Adresse nach Kartenwechsel konnte alte Knochen bekommen; stat: Kurzzeitiger falscher Eintrag beim Neubau. Beide berichtigt (`build/wf1/attack_fire`). hit und name richtig.
- `leaf_trace` upd/time: zwei Lesezugriffe auf dasselbe Zielgewicht, nur bei einem zweiten schreibenden Thread falsch. Berichtigt (`build/wf1/attack_leaf_trace_b`). anim, mark, bsp, clip, poly, nopool richtig.
- `move` pair (Zusammenstoss zweier Koerper in einer Funktion statt 14): richtig, 2,07 Millionen Zufallstests und 12.150 Zombieschritte ohne erreichbare Abweichung.
- `move` step (der zweite Rutschversuch entfaellt, wenn der erste dieselbe Eingabe hatte): NICHT streng bitgleich. Von 44.170 Schritten (8541 gekuerzt) weichen rund 160 ab, meist im letzten Bit; etwa 2 von 50.000 gekuerzten Schritten enden 0,01 Einheiten oder mehr daneben, groesster Fall 2,2 Einheiten (rund 5 cm). Das Original selbst streut staerker: ein letztes Bit in seinen gemerkten Richtungen verschiebt 8 von 17.842 Schritten um mehr als 0,01. Der Merker "steht am Boden" fehlt in 10 von 44.170 Schritten zusaetzlich, gesetzt ist er auch im Original nur in 65 % der Schritte. Entschieden: bleibt drin (0,5 bis 0,6 ms im Server).

### Fehler in eigenen Messwerkzeugen (2026-12-30)
- 19:33: `crowdgpu.py` schrieb 0 nach 2c96404; in der Messfassung zm19s liegt dort die Ruecksprungadresse eines gemessenen Aufrufs. Spiel haengt. Berichtigt (schreibt nur noch bei Varianten mit "+").
- 20:00: `fpbench.py` bildete die Adresse c31c7840 mit `lis`, das im 64-Bit-Betrieb das Vorzeichen erweitert (ffffffffc31c7840): Absturz beim ersten Austausch. Merken: Adressen ab 80000000 nach `lis`/`ori` mit `rldicl r,r,0,32` abschneiden.
- 20:21: `framedump.py`: Spiel steht nach der Aufnahme. Ursache (20:56 gefunden): der spieleigene Thread "hang detect" (5903d8, Merker e12f9c, letztes Lebenszeichen e12f98) laesst das Spiel absichtlich abstuerzen (Schreiben nach Adresse 23), wenn die Hauptschleife laenger als 30 s stillsteht. `snapshot` in `auto.c` schaltet den Merker waehrenddessen aus. Vom Hauptspeicher erreicht der Chip 30000000 + 9f00000, nicht nur 9300000.

- 21:22/21:27: `cmdbench.py` und `vpbench.py`: `from ps3 import *` ueberschreibt eigene Namen (T, check, get, put, ls, a, b, c ...). Beide brachen ab, bevor sie etwas aenderten. Immer nur die gebrauchten Namen einfuehren.
- 22:37: `bench9.py` lud 241 Programme ab d40000 und ueberschrieb damit die Sprungstellen der Messfassung bei d65600: alle Threads standen. Die Messreihe merkte es nicht, weil `where` nach einem Absturz die ALTE Antwort noch einmal ausgibt ("KEINE ANTWORT" davor). `ldfile.load` weist solche Bloecke jetzt ab, `conq.sh` prueft auf "KEINE ANTWORT".
- 2026-12-31, 00:28: `zkill.py` in einem Match, das schon in Runde 20 war: `round20()` fand die Rundenvariablen nicht und beendete das Spiel. Tut jetzt nichts, wenn mehr als 8 Zombies leben.
- 2026-12-31, 00:24: `fpx.py` schickte `mcall ADRESSE n` dezimal, die Konsole liest hexadezimal: ab der 10. Fassung war eine andere eingeschaltet als die Beschriftung sagte. Alte Tabellen berichtigt in `build/wf2/fpload/x/right.txt`.
- 21:56: `fxlive.py` las die Aufnahme um 8 Byte versetzt (Kopf 64 Byte, dann je Bereich 8 Byte Adresse und Laenge: Hauptspeicher ab 72, Chipspeicher ab 80 + 9f00000). Die eigene Pruefung vor dem Schreiben hat es verhindert.

### Weg zu Version 20 (`src/patch/mk20.py`)
- Das erste SPE-Programm (fx_add_mark, d15580, 106960 Byte) zieht in das bisher leere dritte Segment (2ca0000), sein alter Platz d15580..d2f780 wird Raum fuer neuen Code (106 KB), Arbeitsspeicher 2c96300..2ca0000. Kostet 128 KB Speicher. Rezept der Teile: `src/rec20.sh`.
- `mk20.py config.json out.elf` baut aus zm_all10.elf (Version 19); alle Aufrufe gehen direkt in den neuen Code; `"words"` in der Config = Datenwoerter. Messfassung: `IN=build/patch/zm_t20.elf sh make.sh zm20m.json name "Ordner"`, saubere Fassung `sh play.sh build/patch/zm_t20.elf name "Ordner"`. Laeuft im Ersatzlauf am PC (2026-12-30, 19:06).

## Worauf der Prozessor wartet, nach Daten (seit 2026-12-30)
- `regtake.py name sekunden feuer(0/1)` nimmt Stichproben mit allen 32 Registern auf (Plugin `profr`), `dataprof.py name thread` rechnet daraus die Adresse des wartenden Ladebefehls, `entprof.py`, `stride.py` ordnen sie Feldern zu. Aufnahmen q0 (ohne Feuer) und q1 (Dauerfeuer), Version 19.
- Hauptthread q0: 8,3 von 21,7 ms warten auf Daten. Groesster Block sind die Client-Objekte ([f373fc], 0x638 = 1592 Byte je Objekt, Nummer bei +250, Merker bei +630) mit 1,15 ms, vor allem die Zeilen +0, +200, +380 und +600. Der Rest verteilt sich auf Tausende Stellen, keine ueber 0,09 ms.
- Server q1: 9,0 von 21,1 ms. Server-Objekte 17bb2e8 (0x350 Byte): +404 in der Umkreissuche 5a4858 (0,20 ms), +8, +320, +712 in 327d3c; Skriptmaschine 1103980 und 1119280 zusammen 0,39 ms (eben geschrieben und sofort wieder gelesen).
- `smtgain.py`: Schlaeft der Server, laeuft der Hauptthread schneller (hochgerechnet auf ganz ohne Server -3,3 +- 1,2 ms ohne und -9,8 +- 1,4 ms mit Feuer). 10 % weniger Serverlast bringen also grob 0,3 bis 1 ms.

## Nacht zum 2026-12-31: Stand der Version 20 vor dem Endbau
### Gemessen, endgueltige Bauart zmt34m (700/850, Runde 20, volle Horde, `crowdbase.py`, 4 Runden)
- Ruhig 16,7 ms = 59,9 FPS, Dauerfeuer mit dem Todbringer 22,0 ms = 45,5 FPS. Davor zmt33s: 700/850 60,0 / 46,2; 500/650 55,5 / 45,3 (Version 19: 51,2 / 38,3 und 43,2 / 36,1; Original 38,8 / 28,6 und 32,4 / 27,1).
- Im Dauerfeuer ist bei beiden Takten der Prozessor die Grenze (alle Threads zusammen fuellen beide Hardwarethreads), ruhig bei 500/650 fehlen dem Chip noch 1,4 ms bis 60.
- Profil v20_1 (Feuer, mit Messzusatz 23,83 ms): Hauptthread wach 18,1, schlafend 5,7; Server 15,4; Helfer 8,1. Hauptthread: 41d668 7,9 (Warten L31 2,86 = Schlaf 1,76 + eigene Auftraege 1,09; 3e8240 1,71; Punkteanzeige 1,48), Physik 6753ac 2,55 (Schlaf 0,94), Fadenkreuzstrahl 113ae8 1,34, 1538a0 1,28, Vorhersage 1197c8 1,12. Server: G_RunFrame 10,27 (Zombies 6ae684 4,93, Skripte 1,88), Spieler und Schuesse 2,91.
- `spewait.py` (Schlafrunden von rund 65 us je Bild, Feuer / ruhig): fx_update_portalled 22,6 / 6,4 (ein langer Effektauftrag laeuft am Ende allein), r_sceneents 18,9 / 5,1, r_dpvs_dynmodel 13,5 / 7,7, nuge_physics 11,5 / 6,1, collision 9,0 / 4,5, entity_offload_spu 8,0 / 8,8.
### Preise des Grafikchips (500 MHz, mit den Pruefbaenken von mem und shadow)
- Bedingtes Zeichnen je Flaeche: Bericht im Hauptspeicher +352 bis +409 ns, im Chipspeicher (eigene Nummern oder Objekt feed0000, das der Chip annimmt) +102 / +120 ns. Loeschen und Schreiben eines Berichts 41 ns. Berichtsspeicher wechseln und zurueck 0,54 us.
- Sprung in der Befehlsliste 0,79 us, Aufruf und Ruecksprung 1,80 us, beides nur, wenn die Zeichnungen darum herum weniger Arbeit haben: hinter 40 Dreiecken mit 32 Befehlen kostet der Sprung nichts mehr. Der Leser laeuft nur 1 bis 2 us voraus.
- Ferne Sonnenkarte: Listen des Spiels 0,659 ms, kurze Listen 0,401, gepackte Ecken 0,334, fertige Weltkoordinaten in einem Zug 0,157.
- Bytes eines Bildes kommen im Pixelprogramm als k/255 auf halbe Genauigkeit gerundet an (256 von 256 geprueft). Darum FZ5 statt FZ4 in der Tiefenkopie (FZ4: 2430 Pixel um 1 anders).
- Schritt 15 (Figuren, bewegliche Modelle) ruhig 3,028 ms: ohne Dreiecke -1,562, ohne Zeichenbefehle -1,815, auch ohne Zustand -2,252.
### Bauarten
- Messfassung `all7`: alle SPE-Programme liegen im dritten Segment, frei d3ed00..dc3600, Arbeitsspeicher fuer Live-Teile ab 2c9b900 (2c9b680..2c9b8c0 gehoert dem Messwerkzeug: Aufzeichnungen und Adressen seiner Funktionen; am 2026-12-31 um 01:49 durch ein Teil ueberschrieben, das Spiel stand sofort; `partlive.py` weist das jetzt ab). Endfassung `hi=d46280` laesst nur noch 29 KB frei; ab jetzt `hi=d5ee80` (vier SPE-Programme verschoben, 128 KB frei, kostet 100 KB Hauptspeicher; Endfassung laesst dem Spiel rund 700 KB, Messfassung 180 KB).
- Protokoll beim Selberspielen: 5-Sekunden-Fenster in `/dev_hdd0/tmp/tee_bo3_auto.txt`; seit dem Plugin von 01:14 bleiben die letzten zwei Starts als `_1` und `_2` liegen (`src/logrot.py`).
### Haenger am 2026-12-31, 01:24
- Eigenes, noch ungeprueftes Teil (zweiter Teil der eigenen Dreieckslisten, am Ende von r_draw_lit): es benutzte Programmcode des Auftrags als Ablage. Der Auftragskern laedt ein Programm aber NICHT neu, wenn der naechste Auftrag auf derselben SPE dasselbe Programm hat (Kern 12e0..1384), und r_draw_lit laeuft rund 12-mal je Bild. Regel: ueberschriebenen Code am Ende wieder laden und immer zwei gleiche Auftraege hintereinander pruefen.
- Erkennen: `src/hang.py` (Stapel, jetzt auch durch den eigenen Code), `src/hangchip.py` (wie weit kam der Chip, nach den Zeitstempeln von `gpu 1`), `src/hangmore.py`, `src/hangread.py`. Steht get = put, hat der Chip alles abgearbeitet und nicht der Chip haengt, sondern ein Auftrag oder Thread.
### Geprueft: leere Raender der Effektbilder (attack_sprite, 2026-12-31, 01:42)
- Endfassung: `build/wf2/attack_sprite/part2` (in zmt35s) bzw. `attack_sprite/part.json` = Raender und Merkmale je Zeichnung zusammen (ersetzt trim@ UND fxp@). Die Tabelle des Autors schnitt bei 13 von 117 Bildern an 98 Stellen etwas nicht Leeres ab, berichtigt. Pixeltest: 379.048 Bilder, 148,8 Mio. Pixel, 0 fehlend, 0 dazu, 3.515 um mehr als eine Stufe (groesste 10). Pixelflaeche unter Feuer 74,6 %, ruhig 88,8 % des Spiels.
- Merkmale je Zeichnung (fx4): am PC richtig, auf der Konsole bisher 0,000 ms Gewinn, Ursache offen. Nur nehmen, wenn die Messzeile einen Gewinn zeigt, sonst Schaltwort 8.
- Kein Rezept mit zwei dieser Teile zugleich: mem/trim, mem/trim2, attack_sprite/partA, part2, part.json (gleicher Haken 42ff70); fxp von attack_fx und fx (24a86c).

### Messungen im Dauerfeuer in der Nacht zum 2026-12-31 (bo3zmt35s, 500/650, volle Horde, `statab.py 24 1`)
- **A1, Groesse der Effektauftraege** (Konstanten 32.0 und 128 Woerter in 43ea24/43ea28, das Spiel legt bis zu 60 Elemente in einen Auftrag): Spiel 20,65 ms; 19 je Auftrag 20,33 (**-0,32 +- 0,15**); 36 je Auftrag 20,32 (**-0,33 +- 0,15**). Kommt in Version 20 (43ea24 = 41700000, 43ea28 = 42700000).
- **A2, r_dpvs_dynmodel in die vordere Schlange**: -0,06 +- 0,16, bringt nichts, bleibt draussen.
- **Regen ueber 3df5d8 abschalten**: in jedem Schritt 0,000 ms, der Aufruf zeichnet die Wolken also nicht.
- Schritte des Grafikchips, ruhige Szene 0, 500 MHz (zm_t35s, 01:47): Sonnenschatten 1,506; Lampenschatten 0,422; Tiefe 1,096; Waffe 0,707; Figuren und bewegliche Modelle 2,545; feste Modelle 1,683; Waende 2,821; Lichtkarten 0,766 + 0,258; durchsichtig 1,005; Effekte 0,651; Nachbearbeitung 2,922.
- **Halt um 01:49**: Teil `pose2` bekam als Arbeitsspeicher 2c9b680, dort liegen in der Messfassung die Aufzeichnungen und die Funktionsadressen des Messwerkzeugs (cbw 2c9b880). `partlive.py` schreibt beim Laden Nullen dorthin, damit sprang das Spiel sofort ins Leere. Kein Fehler des Teils. `partlive.py` weist solche Adressen jetzt ab.
- **A3, 4 statt 16 Modelle je Auftrag** (3e8644/3e8648): -0,10 +- 0,10 im Dauerfeuer, -0,08 +- 0,16 ruhig, bleibt draussen. Das Umschalten im laufenden Spiel hat es um 02:06 angehalten: Die beiden Woerter wurden nacheinander geschrieben, dazwischen entstand ein Auftrag mit -6 Modellen. Lehre: Woerter, die zusammengehoeren, muessen einzeln in jeder Reihenfolge schaltbar sein oder hinter einem Schaltwort stehen.
- **pose2 und ik** (Skelette am Server): +0,04 +- 0,17 und -0,00 +- 0,14, bleiben draussen.
- **A4, Aufraeumen der Effekte nicht auf der SPE** (vier Woerter in den verschobenen SPE-Programmen 2cda720, 2cf32d0, 2cc34d8, 2d0b9f0): +0,03 +- 0,13 im Dauerfeuer, -0,25 +- 0,14 ruhig. `code` und `words` des Messwerkzeugs lehnten Adressen ab dd0000 ab (der erste Lauf war deshalb wirkungslos), `w32` geht; ab dem naechsten Neustart koennen es alle drei.
- **Was bremst im Dauerfeuer?** (`build/whatif`, je 1 ms Wartezeit an einer Stelle eingebaut, 16 Runden, Ausgangswert 20,52 ms): Hauptthread am Anfang der Szene +0,60 +- 0,18; am Ende der Szene +0,92 +- 0,22; Server +0,27 +- 0,24; Helfer +0,04 +- 0,24; Zeichenthread +0,32 +- 0,22; Grafikchip auf 8x8 Pixel gestellt -0,05 +- 0,28. Nur die Kette des Hauptthreads zaehlt, der Grafikchip ist im Dauerfeuer auch mit 500 MHz keine Grenze.
- **SPE-Programme warten je Wort auf den Speicher** (gefunden von r2_waitscene): entity_offload_spu macht 65.000 einzelne Uebertragungen je Bild, 50.000 davon lesen 1, 2 oder 4 Byte, nur 4,5 von 16 ms wird gerechnet. In den anderen Programmen ist es genauso (fx_update_portalled 3,5 von 6,5 ms Warten, fx_update_remaining 2,5 von 3,7, r_sceneents_model 0,7 von 1,4). Aufgabenblatt `build/wf1/SPE.md`.

### Prozessorteile richtig messen: Grafikchip aus dem Weg (2026-12-31, 02:50 bis 03:02, bo3zmt35s, 500/650, volle Horde)
- **Einzeln, mit normalem Bild** (Dauerfeuer, 24 Runden): sys + spin + lob -0,39 +- 0,16; wecken -0,01 +- 0,19 (ruhig -0,24 +- 0,14); neue Sichtpruefung `dpvs` -0,21 +- 0,12; Strahlen `fig` -0,08 +- 0,19; Gebaeude `occ` -0,12 +- 0,13, beide -0,22 +- 0,13; Zeilenspeicher im Figurenprogramm -0,18 +- 0,11 (ruhig -0,03 +- 0,09).
- **Alle zusammen mit normalem Bild**: Dauerfeuer 20,42 -> 20,15 ms (-0,27 +- 0,11), ruhig 18,02 -> 17,95. Der Grafikchip braucht bei 500 MHz im Dauerfeuer selbst rund 20 ms und verdeckt alles, was darunter liegt.
- **Alle zusammen mit `clip 1 8 8`** (Chip malt nur 8x8 Pixel, wie bei hohem Takt): Dauerfeuer **20,04 -> 17,99 ms (-2,05 +- 0,11)**, mit `wecken` 17,88 (-2,16 +- 0,14); ruhig 16,85 -> 16,70 / 16,67 (Grenze des Bildschirms). Ruhig ist damit nur noch der Chip die Grenze.
- **Regel ab jetzt**: Prozessorteile immer mit `clip 1 8 8` messen (am Ende `clip 0 0 0`), Chipteile mit den Zeitstempeln des Chips. Alles, was vorher ohne `clip` als "bringt nichts" galt (A2, A3, A4, ik, pose2, link), wird so wiederholt.
- **pmread, ein Wort im Auftragskern der SPEs** (b0bbdc 08214394 -> 32000600): eine SPE ohne Auftrag fragt die Schlangen ohne Pause ab und schreibt dabei die Zahl der wartenden Auftraege jedes Mal zurueck (getllar + putllc mit "oder 0"); damit nimmt sie dem Prozessor staendig die Zeile weg. Nur lesen: ruhig -0,24 +- 0,11 ms, Dauerfeuer -0,24 +- 0,21 (mit `clip`).
- **SPE-Uebersetzer** spu-gcc 4.1 macht aus Mal und Plus von selbst einen Befehl (fma, eine Rundung weniger). Fuer gleiche Ergebnisse wie das Spiel `asm("" : "+r"(x))` dazwischen und das Listing lesen (gefunden von attack_spe in der neuen Sichtpruefung: Objekt haette fehlen koennen).

### Weitere Stufen mit freiem Chip (2026-12-31, 03:02 bis 03:21, `clip 1 8 8`, Dauerfeuer, 24 Runden)
- **Kleines Programm fuer Patronenhuelsen und lose Teile** (`r_sceneents_model`, Agent spe_ents): obendrauf **-0,64 +- 0,15 ms**. Das Spiel schickte fuer jedes Modell ohne Knochen das grosse Figurenprogramm los.
- Mit A1, sys/spin/lob, dpvs, fig, occ, cache, r_sceneents_model und pmread zusammen: **17,12 ms = 58,4 FPS** im Dauerfeuer in die volle Horde (Anfang der Nacht 20,3).
- Darauf einzeln: A4 (Aufraeumen der Effekte nur noch auf der PPU) -0,08 +- 0,10; link 0,00 (raus); zweites Paket Hauptthread p2 -0,11; wake2 +0,12 (endgueltig raus); A2 -0,10 (ein Wort, drin).
- **Der Bildschirm begrenzt bei 16,68 ms.** In der Naehe davon sieht jeder Gewinn zu klein aus. Seit 03:15 bekommt der Hauptthread beim Messen deshalb **2 ms kuenstliche Last** (`build/live/r2b/last.json`, Wort 2c9ed04 = Ticks, 26f70 = 2 ms).
- Mit dieser Last: altes Figurenprogramm 19,17 ms -> **cache2 (Zeilenspeicher mit Vorausholen, r2_waitscene) -0,80 +- 0,14** -> frueherer Start der Figuren (early) weitere -0,11 -> **Effektprogramm fx_update_portalled mit Zeilenspeicher (spe_fx) weitere -0,31**. Ergebnis 17,95 mit Last = rund 16,0 ms ohne = **62 FPS, soweit es den Prozessor betrifft**.
- Zeilen dafuer erzeugt `build/live/r2b/mkline.py` (alles Angenommene an, Last an, am Ende alles zurueck).
- **Neue Sichtpruefung `dpvs`, berichtigte Fassung** (attack_spe): passt jetzt an die Stelle des alten Programms (1368 Woerter, kein neuer Platz). Berichtigt: Rundung, zu kleiner Stapel ab 33 Ebenen des Baums. Laengster Auftrag 2,50 -> 0,88 ms im Zeitmodell.

### Gesamtfassung bo3zmt36s auf der Konsole (2026-12-31, 03:38 bis 03:43, `crowdbase.py`, 4 Runden, volle Horde Runde 20)
| Takt | ruhig | Dauerfeuer in die Horde |
|---|---|---|
| 700/850 | 16,6 ms = **60,1 FPS** (Bildschirmgrenze) | 17,8 ms = **56,2 FPS** (einzelne Runden 16,7 bis 18,7) |
| 500/650 | 17,9 ms = **55,9 FPS** | 20,5 ms = **48,7 FPS** |

- Vergleich Dauerfeuer bei 700/850: Original 28,6, Version 19 38,3, Abend des 30.12. 45,5. Bei 500/650: 27,1 / 36,1 / 45,3.
- Drin sind alle angenommenen Prozessorteile der Nacht (mkparts.py, all20.sh, Lauf `t36`: 96 Teile, 5253 Stellen, 184 KB Code). Fuer die Messfassung stehen die neuen Teile hinten, damit alle aelteren Adressen gelten (`build/live/t36a.json`).
- Bei 500/650 ist jetzt ueberall der Grafikchip die Grenze, bei 700/850 nur noch der Hauptthread unter Dauerfeuer (etwa 1,1 ms ueber der Bildschirmgrenze).
- Sauberkeit (cleanall): Server wie bisher 2879 / 1765 Worte (alle ohne Bedeutung, seit zm_t22 gleich), Hauptthread 780 / 777 statt 731 / 732: die Mehrworte sind die Zaehler von A1 (sieben Auftraege mehr), von attack_fig im Interpreter bestaetigt.

### Haenger am 2026-12-31, 03:23
- Messteil `flip` von sim (Betriebsart 3) schrieb Chipbefehle zwischen den Aufruf des Treibers (e944) und den Anfangszustand danach. Der Chip blieb stehen, das Spiel beendet sich nach 30 s selbst. **Regel: zwischen dem Flip-Aufruf und dem Anfangszustand nichts in die Befehlsliste schreiben.** Alle Flip-Teile sind aus Version 20 raus.
- Erkennbar daran, dass ein Messwerkzeug minutenlang nichts ausgibt (jede Anfrage wartet dann bis zum Ende).

## Version 20 FINAL (2026-12-31, `bo3zmt38s` & `Zombies 20 Zum Spielen`)
### Grafikfehler-Ursache und Fix (`fpo` `.bss`-Bug, betrifft auch Version 19)
- Symptom auf `.107` (Version 19) und `.101` (`Gesamt D`): schwarzes Flimmern an Gebäuden, grell-helle Zombies, kurze Black-/Greenscreens.
- Live-Isolierung: ZCULL + `fpo` Min-8-Regs (`dc8418=8`) ohne Shader-Kürzer (`dc8404=0`) = 0 Fehler; Kürzer (`dc8404=1`) an = sofortiges Flimmern, verschärft unter `sw=5, min=92`.
- Ursache in `src/spe/fpow.c` & `src/spe/fpov.c`: `static u32 ready;` lag in `.bss` (`0x23300`) außerhalb von `fpo.bin` (`0x20e00..0x23020`), während `PAT[256]` 30 KB weiter bei `0x2a7c0..0x2b7c0` lag. Andere SPE-Jobs (`r_draw_lit`, `r_sceneents`, `fx_update`, `nuge_physics`) auf derselben SPE überschrieben `PAT[256]`, ohne `0x23300` anzufassen. Der nächste `r_shaderpatch_ps3`-Job lud `fpo.bin` neu (`.bss` blieb unberührt), sah `ready == 0x5a5a`, übersprang `init()` und baute kaputte Pixelprogramme.
- Fix: `static u32 ready __attribute__((section(".data"))) = 1;` liegt jetzt in `fpo.bin` (`0x23020`) direkt neben `have` (`0x23010`). `zm_all10.elf` damit neu gebaut (0 Fehler in `src/spe/all.sh fxseq.blob`, 0 Flimmern auf Konsole).

### Bisektion Kartenstart-Hänger (`ilists` → Version 21)
- `t37` (mit `ilists` = `models/v2/part/final3`) blieb beim Kartenstart nach 3,9 s stehen (RSX bei `get=0x3859ebe0` an ungepatchtem `r_shaderpatch_ps3`-Selbstsprung `2859ebe0`, 0 laufende SPE-Jobs).
- Bisektion: `Bisect A` (ohne `ilists`/`drawcache`/`spefx`/`phys`) lief; `Bisect B` (`Bisect A` + `ilists`) hing exakt an derselben Stelle; `t38` (`Bisect A` + `spefx` + `phys` + `drawcache`, ohne `ilists`) lief stabil. `ilists` ist für Version 21 zurückgestellt.

### Endfassung `bo3zmt38s` / `Zombies 20 Zum Spielen` (101 Teile, 6831 Worte, 48 KB Code frei)
- `src/ldfile.py`: `give` von `0x2c9ec00` auf `0x2c9f900` verschoben (wegen `lamps`-Arbeitsspeicher bis `0x2c9f7c0`).
- `crowdbase.py 4` (Runde 20, volle Horde, `logs/newbase_t38_bench.log`):
  - **500/650:** ruhig **58,2 FPS** (`17,2 ms`, Spitze `60,2`), Dauerfeuer **54,5 FPS** (`18,3 ms`, Spitze `56,1`).
  - **700/850:** ruhig **60,0 FPS** (`16,7 ms`), Dauerfeuer **55,2 FPS** (`18,1 ms`, Spitze `59,0`).
- Stabilität komplett bestanden: Tod → Lobby → neues Match, zweite Karte *Der Eisendrache* (**60,09 FPS** @ 500/650), 2× Kaltneustart (`logs/stab_restarts_t38.log`), 60-Minuten-Dauerlauf (`logs/soak_v20_full.log`: 30,7 min @ 700/850 `60,0 / 59,9 FPS`, 30,7 min @ 500/650 `55,5 / 56,4 FPS`, freier Speicher konstant `180 KB`, `v20check` nach 61,4 min fehlerfrei).
- Spiel-EBOOT ohne Messwerkzeug gebaut mit `src/play.sh` aus `build/patch/zm_t38s.elf` (`all7`): `PS3/Zombies 20 Zum Spielen/EBOOT.BIN` (`signcheck.py` alle 8 Segmente `True`, RPCS3-Starttest bestanden).

## Version 21 FINAL (2026-12-31, `bo3zmt42s` / `Zombies 21 Zum Spielen`)
- **Build:** 110 Teile, 7.974 geänderte Worte, 280 KB neuer Code (`d15580..d5b800`, 13 KB frei bis `d5ee80`), Arbeitsspeicher `2c96300..2c9f600`. Rezept `build/live/t42.json`, Skript `build/live/v21/build_t42.sh`. Spiel-EBOOT ohne Messwerkzeug: `PS3/Zombies 21 Zum Spielen/EBOOT.BIN` (`7.220.224` Bytes, SHA-256 `98e12dcd7aa4f6074c30e0391184b01993917ef2c3ca69424879b88be8399744`).
- **Gelöster `ilists`-Kartenstart-Hänger (33 SPU-Worte in `mkpart3.py`):** In `r_draw_lit_static_model` (`0xbbec8c..0xbbecb4`), `r_draw_lit_bsp` (`0xbab114..0xbab13c`) und `r_draw_lit` (`0xb91c4c..0xb91c74`) startete das Spiel `r_shaderpatch_ps3` vor `flush()`, sodass der 4-KB-Flush beim Kartenstart bereits gepatchte Shader mit dem alten Selbstsprung (`2819cbe0`) überschrieb. Neu: erst `end()` + `flush()`, dann `r_shaderpatch_ps3` (0 Extra-Bytes, 0 Hänger in allen Kaltstarts und Matchwechseln).
- **Reparierte RSX-Selbstumschaltung (`late.S`/`late.c`):** `late_end` liegt jetzt am Einstieg von `0x3cdf9c` (vor dem VSync-/Leerlauf-Warten) mit 4-Bilder-Einschaltentprellung (`late_set = { 4400, 3950, 4, 4 }`, `t_late.py`: `cases 6096 wrong 0`).
- **Weitere neue Teile in Version 21:** `rays` (`rmap` + `rpbox`), `shcopy` (65 Worte in `r_shaderpatch_ps3`), `bspadd` + `bspsun` (471 + 412 Worte in `r_add_bsp`/`sun`), `near` (`NEARW=2`), `np2`, `pdat`. Verworfen nach Live-A/B: `pm_take`/`pm_kn` (`17,6`/`17,5 ms` vs. `base` `17,7 ms`, kein `attack_cache`-Urteil).
- **Messwerte (`crowdbase.py 4`, Runde 20 volle Horde, Out-of-the-Box):**
  - 500/650 Stock: **59,9 FPS** (`16,7 ms`) ruhig / **53,3 FPS** (`18,8 ms`) Minigun-Dauerfeuer (vs. v20 `58,2 / 53,1`).
  - 700/850 OC: **59,9 FPS** (`16,7 ms`) ruhig / **56,4 FPS** (`17,7 ms`, Spitze **58,6 FPS**) Minigun-Dauerfeuer (vs. v20 `59,9 / 54,4`).
- **Stabilität:** 42-Minuten-Dauerlauf (31 Runden @ 700/850: **59,9 / 59,9 FPS**; 31 Runden @ 500/650: **57,3 / 57,8 FPS**; freier Speicher konstant **180 KB**), Tod → Lobby → Neues Match, 2× Kaltneustart, `v20check` 0 Fehler.

## Version 22 FINAL (2027-01-01, `bo3zmt43s` / `Zombies 22 Zum Spielen`)
- **Build:** 114 Teile, 8.615 geänderte Worte, 288 KB neuer Code (`d15580..d5d700`, 5 KB frei bis `d5ee80`), Arbeitsspeicher `2c96300..2c9f700`. Rezept `build/live/t43.json`, Skript `build/live/v22/build_t43.sh`. Spiel-EBOOT ohne Messwerkzeug: `PS3/Zombies 22 Zum Spielen/EBOOT.BIN` (`7.223.872` Bytes, SHA-256 `131e391f7de4b2cb7b13c7a83348eca3753f59809565f33210c5129a639d6b0d`).
- **Neue Optimierungen in Version 22:**
  - `jobadd4` (`order + store + overlap`, ersetzt `leaf_sys_jobadd`): live über 312.131 Jobs gemessen (`1,450 -> 1,346 µs`/Job, Stalls `>50 µs` `-40 %`, `-0,11 ms` Main).
  - `pose2 + ik` (`attack_r2_server/part.json`, ersetzt `attack_fire_pose`) + `srvlink` (`5eec80`): entlastet Server- & PPU-SMT-Last während `G_RunFrame`.
  - `collnew` (`nuge_physics_collision`, 176 Worte in place bei `c59f80`): Atomics `-68 %` (`2.708 -> 864`), SPE-Zeit `2,701 -> 2,189 ms` (`87/87` `canon.sh`).
  - `fxspu` (`linecache.py` für `fx_add_mark` `1,216 -> 0,566 ms` / `-77 %` Gets, `fx_draw` `0,876 -> 0,804 ms`, `fx_elemsetup` `1,363 -> 1,296 ms`, `0` diff bytes in `fire`/`r20c` mit `keepls=1, junk=1`).
  - Verworfen nach Live-A/B: `early` (`-0,01 ms` Feuer / `-0,02 ms` ruhig).
- **Messwerte (`crowdbase.py 4`, Runde 20 volle Horde, Out-of-the-Box):**
  - 700/850 OC: **60,0 FPS** (`16,7 ms`) ruhig / **57,6 FPS** (`17,3 ms`, Spitze **59,1 FPS**, alle 4 Runden `56,9–59,1 FPS`!) Minigun-Dauerfeuer (vs. v21 `56,4`, v20 `54,4`).
  - 500/650 Stock: **59,3 FPS** (`16,9 ms`, R2–4 **59,9 FPS**) ruhig / **53,2 FPS** (`18,8 ms`, Spitze 54,8) Minigun-Dauerfeuer.
- **Stabilität:** 31-Minuten-Dauerlauf (23 Runden @ 700/850: **59,9 / 59,9 FPS**; 23 Runden @ 500/650: **57,2 / 57,9 FPS**; freier Speicher konstant **180 KB**), Tod → Lobby → Neues Match, 2× Kaltneustart, `v20check` 0 Fehler.


## Version 23 FINAL (`t44`, 01.01.2027)
- **Umfang:** 118 Teile, 8.626 geänderte Worte, Code `d15580..d60f80` (302 KB), Arbeitsspeicher `2c96300..2c9fc00`, kompaktes Endlayout `hi=d77300` (**+320 KB** freier Spielspeicher im Betrieb: **500 KB** statt 180 KB).
- **Neu gegenüber Version 22:**
  - `rep` (`attack_rep/final`, RSX): Occlusion-Reports im RSX-VRAM (`feed0000`, `0,41 -> 0,13 µs`), 0 B Arbeitsspeicher.
  - `glow1` (`attack_rep/glow1/final`, RSX): 8-Bit-Glow-Read (`u = sqrt(1 - 2^(-1,3*glow))`), live 121.213 Frames, 0 Fehler.
  - `down` (`post/down`, RSX): legt die ersten beiden Post-Processing-Downsample-Pässe zusammen (`121.691 / 121.691` Frames = 100,0 %, 0 Fallbacks).
  - `anw` (`build/live/v23/part_anw.json` aus `wf1/r2_main/p4/`, PPU Main Thread, `NREC=35, RES=12`): zieht `anim_all` in freie Physik-Wartezeiten vor (`10,17 Mio.` Entitäten im Dauerlauf fehlerfrei).
  - `pdat.S` Controller-Fix (`add 5,5,4; lwz 0,-112(5)`) für echten PS3-Controller in Mess-EBOOTs; `src/play.sh` auf NPDRM (`make_self_npdrm`, `type=0x8`, `0x7c80b0` übersprungen) umgestellt.
  - `src/ldfile.py` (`give` auf `0x2c9fe80`) & `src/soak.py` (`sys 352` auf `0x2c9ff00`) sauber hinter `RECS` (`0x2c9fc00..0x2c9fe40`) gelegt.
- **Verworfen:** Generischer `linecache` für `model_skel`, `dobj_skin`, `dobj_skel`, `r_add_staticmodel_sun` (streamen einmalige Puffer -> langsamer bzw. Diffs).
- **Ergebnisse (`crowdbase.py 4`):**
  - **500/650 Stock:** ruhig **59,9 FPS** (`16,7 ms`, +0,6 FPS), Dauerfeuer **54,5 FPS** (`18,3 ms`, +1,3 FPS, Spitze 56,2).
  - **700/850 OC:** ruhig **59,9 FPS** (`16,7 ms`), Dauerfeuer **57,9 FPS** (`17,3 ms`, +0,3 FPS, R4: **60,0 FPS**).
- **Stabilität (`ALL_V23_STABILITY_OK`, 44,5 min):** 31-Minuten-Dauerlauf (23 Runden @ 700/850: **59,9 / 59,9 FPS**; 23 Runden @ 500/650: **57,2 / 57,8 FPS**; freier Speicher konstant **500 KB**), Tod → Lobby → Neues Match, 2× Kaltneustart, `v20check` + `v23check` 0 Fehler.

## Version 24 FINAL (`t45`, 01.01.2027)
- **Umfang:** 119 Teile, 8.653 geänderte Worte, Code `d15580..d61700` (304 KB, 87 KB frei bis `d77300`), Arbeitsspeicher `2c96300..2c9fc00` (0 B Extra-Arbeitsspeicher), freier Spielspeicher konstant **500 KB**.
- **Unsterbliche-Horde-Dauerfeuer-Analyse (`src/crowdbase_hard.py`, `logs/v24_probe.log`):**
  - Fixiert alle ~20+ lebenden Zombies auf `32.767 HP` vor 3,5 s Minigun-Dauerfeuer (0 Kills).
  - Befund auf v23: bei 700/850 MHz (`56,1 FPS`) lag **`RSX_idle = 16,41 %`** und **`SPE frei, obwohl Arbeit wartet = 20,24 %` (`11,02` wartende Jobs)** — hartes Dauerfeuer war bei 700/850 zu 100 % CPU+SPE-limitiert, nicht GPU-limitiert!
  - RSX-Hardware-Probe (`boundsbench_500`): PS3-RSX Depth Bounds Test verwirft ferne Pixel in 8×8-Blöcken zu `0,017×` Kosten (`98,3 %` früh verworfen, `0,000 ms` Overhead) — als Grundlage für spätere 500/650-Effekt-Optimierungen dokumentiert.
- **Neu gegenüber Version 23 — `pm_kn` SPE-Job-Queue-Kernel (`build/live/v24/part_pmkn.json`, `wf1/r2_server/pm/`, 27 Stellen + 1.920 B `kn.S`):**
  - Verhindert 214×/Frame nutzloses Spin-Requeuing blockierter `r_model_skin`-Jobs, reduziert Job-Übernahme von 26 → 9 DMA-Transfers, lädt das nächste SPE-Programm vorab, ruhiges Polling.
  - Offline-Multi-SPE-Simulator (`pmtest.py`, `kn_ip` exakt wie in `t45`): **200 Durchläufe, 2.109.444 Schritte, 0 Fehler** (`2.077` Live-Fetches, `39.006` ok / `3.850` verlorene `putllc`).
  - Live-A/B (`logs/v24_pm_kernel_ab.log`): **700/850 echtes Bild** `57,0 → 58,8 FPS` (**+1,8 FPS**, Main-Szene `-1,16 ms`); **700/850 CPU+SPE (`clip 1 8 8`)** `56,8 → 58,9 FPS` (**+2,1 FPS**, `SPE_starve 30,3 % → 17,8 %`), 4/4 Runden gewonnen.
- **Ergebnisse (`logs/v24_t45_bench.log`):**
  - **Standard `crowdbase.py 4`:** 700/850 ruhig **59,9 FPS** / Dauerfeuer **58,5 FPS** (+0,6 FPS ggü. v23, R3 **59,8 FPS**); 500/650 ruhig **59,9 FPS** / Dauerfeuer **54,6 FPS** (Spitze **56,5 FPS**).
  - **Unsterbliche Horde `crowdbase_hard.py 4`:** 700/850 ruhig **59,9 FPS** / HART Dauerfeuer **57,6 FPS** (**+1,5 FPS** ggü. v23 `56,1`, Main-Szene `-1,47 ms` auf `14,17 ms`); 500/650 ruhig **60,0 FPS** / HART Dauerfeuer **53,9 FPS** (`RSX_idle 0,11 %`, CPU+SPE `59,1 FPS`).
- **Stabilität (`ALL_V24_STABILITY_OK`, 43 min 44 s, `logs/stab_restarts_t45.log`):** 31-Minuten-Dauerlauf (23 Runden @ 700/850: **60,0 / 59,9 FPS**; 23 Runden @ 500/650: **56,6 / 57,5 FPS**; freier Speicher konstant **500 KB**), Tod → Lobby → Neues Match, 2× Kaltneustart, `v20check` + `v24check` 0 Fehler (`121.179` Frames geprüft).
- **Release-PKG-Skript (`build/live/v24/make_pkg.py`):** Baut lokal ein `ContentType=0x04` (GameData) / `PackageType=0x08` (Overwrite) `.pkg` mit originaler `PARAM.SFO` (`CATEGORY=GD`) + `USRDIR/EBOOT.BIN` (`make_self_npdrm`), finalisiert mit `package_finalize` und kryptografisch gegen den Retail-AES-CTR-Key + SHA-1-Footer geprüft.
- **PS3HEN-Live-Verifikation (4.90 CEX PS3HEN 3.2.2, 500/650 Stock, `logs/v24_hen_soe_bench.log`):**
  - Dieselbe NPDRM-Release-`EBOOT.BIN` und dieselbe `.pkg` installieren und starten direkt auf **CFW (CEX/DEX/PEX) und PS3HEN** (inkl. Online-Zombies). Auch das Mess-Plugin läuft auf PS3HEN mit der 3.55-Retail-signierten `tee_bo3_auto_r4.sprx`.
  - **1:1-Benchmark Shadows of Evil (Runde 20, volle Horde, 500/650 Stock):** `crowdbase 4` ruhig **59,8 FPS** (`16,7 ms`) / Minigun **52,4 FPS** (R1 `56,6`, mit aktivem webMAN-FPS-Overlay); `crowdbase_hard 4` (20+ unsterbliche Zombies, 0 Kills) ruhig **59,6 FPS** (`16,78 ms`) / HART Dauerfeuer **53,6 FPS** (`18,65 ms`, R2 `54,5`) vs. DEX/CFW `53,9 FPS` (`18,55 ms`) → **0,10 ms Differenz (PS3HEN hat praktisch 0,0 FPS Verlust!)**. Alle 119 Teile zu 100 % aktiv.
  - **The Giant (`zm_factory`, 500/650 Stock auf HEN):** Richtung Teleporter **59,9 FPS** (`15,95 ms` 3D); offener Zentralhof Richtung Uhrturm + Zombies **44,9 FPS** (`21,60 ms` 3D, `RSX_idle = 0,00 %`): `LIT 6,06 ms` (Zombies + bewegliche Hofmodelle), `TRANS 2,54 ms` (Fabrik-Fenster/Gitter/Schnee), `LIT_STATIC_MODEL 2,58 ms`, `LIT_BSP 2,03 ms`, `Schatten 1,99 ms`, `Tiefe 1,75 ms`, `NACHBEARBEITUNG 2,93 ms` → reines 500-MHz-RSX-Limit (auf 700/850 OC rechnerisch ~15,4 ms = 60 FPS).
