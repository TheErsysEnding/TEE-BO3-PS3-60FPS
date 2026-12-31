# Aufgaben für viele Agenten (Stand 2026-12-30, nach Version 19)

Alle Adressen, Messwerte und Fallen stehen in `TECHNIK.md`. Jede Aufgabe ist am PC unabhängig von den anderen: untersuchen, neuen Code schreiben, Gleichheit mit aufgezeichneten Spieldaten beweisen.
**Auf die Konsole greift nur die leitende Sitzung zu, nie ein Agent.** Eine Aufgabe ist fertig, wenn (1) der neue Code auf aufgezeichneten Eingaben dieselben Ergebnisse liefert wie das Original,
(2) die geänderten Stellen und die Größe feststehen und (3) eine Schätzung in ms je Bild dabeisteht. Gemessen wird danach durch Umschalten in derselben Szene, übernommen nur mit Bildvergleich.

Ziel: 16,7 ms je Bild. Stand Version 19 in der vollen Horde: siehe `TECHNIK.md`. Bei 700/850 bremst die PPE, bei 500/650 der Grafikchip.

## A. Prozessor (PPE), entscheidend bei 700/850

| Nr | Aufgabe | Stelle | heute je Bild | Ansatz |
|---|---|---|---|---|
| A1 | Treffersuche der eigenen Schüsse | 113ae8 | 1,5 bis 2,0 ms beim Dauerfeuer | je Schuss rund 4 Strahlen beim Client und 5 beim Server, zusammen rund 490 Objekttests: Vorprüfung mit Hüllkugeln und Vektoren, dann prüfen, ob ein SPE-Job die Strahlen übernehmen kann |
| A2 | Zeichenlisten und Renderer | d1e70 | 5,2 ruhig, 8,6 mit Feuer | trennen: wie viel ist Warten auf r_sceneents / r_dpvs_dynmodel / entity_offload_spu, wie viel eigenes Rechnen; Sortieren und Zusammenstellen auf eine SPE |
| A3 | Figuren vorbereiten | 96d90 | 4,1 bis 4,9 | größter einzelner Block auf dem Hauptthread; Schleifen über Objekte mit Vektoren und Vorausladen, unnötige Arbeit für nicht sichtbare Figuren finden |
| A4 | Physik fallender Körper | 6753ac | 1,0 in der Menge, 2,2 mit Feuer | wartet auf nuge_physics und nuge_physics_collision (alle sechs SPEs voll): SPE-Code der Jobs kürzen; Animationszeit 16b87c (1,0 ms) in die Wartezeit legen |
| A5 | Portale und Texturrunde | 417d00, 418dec | 1,0 bis 1,3 und 0,7 | neben den Figuren rechnen; gemeinsame Daten zuerst mit `race.py` ausschließen, Stapel- und Threadspeicher prüfen |
| A6 | Vorausberechnung der eigenen Bewegung | 1197c8 | bis 3,2 mit Feuer | `pred.c` erweitern: warum greift die kurze Fassung in der Menge nicht immer |
| A7 | Spielserver | eigener Thread | 21, mit Feuer 27 | teilt sich den PPE mit dem Hauptthread: teuerste Funktionen der Zombies (Wegsuche, Skripte) mit `prof.py` suchen |
| A8 | Ton auf dem Helfer | 5f9834 | 10 bis 13,7 | nach room und scan der größte Rest auf dem zweiten Hardware-Thread |
| A9 | Anzeige von Punkten und Munition | 4597d8, 53deb4, 53d948 | bis 2,3 | nur neu anordnen, wenn sich etwas geändert hat (hud.S machte dieselbe Arbeit nur schneller: kein Gewinn) |

## B. Grafikchip (RSX), entscheidend bei 500/650

| Nr | Aufgabe | heute je Bild (500 MHz) | Ansatz |
|---|---|---|---|
| B1 | Kürzer beschleunigen | 18 us je Programm | Zwischenspeicher im lokalen Speicher ist gebaut und am PC geprüft (`src/spe/fpo_spuk.c`, 6,9 us auf der aufgenommenen Folge), im Spiel noch nicht. Weiter: Kürzer selbst auf 10 us bringen und eine Tabelle im Hauptspeicher. Schlüssel: Prüfsumme (128 Bit) über das fertige lange Programm. Im selben Bild wiederholen sich bei den Effekten 14 von 35 (8 Plätze im lokalen Speicher genügen), aus dem Bild davor sind bekannt: Effekte 20 von 35, LIGHTMAP_BSP 106 von 115, Figuren 58 von 146, feste Modelle 28 von 85, Wände 11 von 72 (dafür braucht es eine Tabelle im Hauptspeicher). Dann lohnt es sich auch für Wände, Modelle und Figuren (4 bis 12 % weniger Befehle) |
| B2 | Programme besser paaren | alle Schritte | der Chip kann zwei Befehle je Takt ausführen: Reihenfolge der gekürzten Programme danach ordnen, Taktmodell an der Konsole eichen (`pausgpu.py`) |
| B3 | Schatten | 2,5 bis 3,0 ms | 1024er Karte mit rund 2700 Aufrufen und vier 512er, alles in jedem Bild neu: festen Teil behalten, Aufrufe außerhalb des Bildes weglassen |
| B4 | Teure Stellen der Karte | 5,2 ms mehr als an billigen | bewegliche Modelle +1,4, Schatten +1,1, feste Modelle +1,0, Durchsichtiges +0,7, Wände +0,5: Welche Modelle sind es, wie viele Punkte liegen auf wenigen Pixeln |
| B5 | Nachbearbeitung | 3,3 ms | Kantenglättung 0,75, Farbkorrektur 0,77, Rest kleine Durchgänge mit Leerlauf dazwischen; Farbwürfel nur neu rechnen, wenn sich die Zahlen ändern |

## C. Spiel und Patcher

| Nr | Aufgabe |
|---|---|
| C1 | Der eine ungeklärte Hänger kurz nach dem Matchbeginn (1 von rund 14 Starts, Version 18): alle eigenen Eingriffe auf Wettläufe beim Laden prüfen |
| C2 | Patcher für Nutzer: eigene entschlüsselte EBOOT einlesen, Prüfsumme prüfen, geänderte Wörter und eigenen Code einsetzen, neu signieren. Keine Spieldateien, keine Schlüssel im Paket |
| C3 | HEN: Was muss an der EBOOT anders sein, damit sie auf HEN startet |
| C4 | Multiplayer-EBOOT: dieselben Funktionen suchen, Teile übertragen (nur offline testen) |
| C5 | Andere Zombies-Karten und Splitscreen: feste Annahmen der Teile suchen |

## Werkzeuge am PC (alle in `src`, ohne Konsole benutzbar)

| Zweck | Werkzeug |
|---|---|
| PPE-Code lesen | `d.py von bis` (Zerlegung), `callers.py addr` (Aufrufer), `xref.py addr`, `strref.py addr` |
| Aufgenommene Profile auswerten | `prof.py name thread [self\|incl\|hot\|tree fn]` (Aufnahmen in `logs/zm6/*.prf`), `race.py fnA fnB` (gemeinsame Daten zweier Programmteile) |
| Aufgenommene Bilder des Grafikchips | `passlist.py hf0 [Schritt von bis]`, `cmddraw.py`, `fpstat.py`, `fpdis.py` (Aufnahmen hf0 und hf1: zwei Bilder der vollen Horde) |
| SPE-Code | `spe/all.sh` (übersetzen, am PC nachbauen, Ergebnis vergleichen, Takte zählen), `spe/spuprof.py`, `spe/spuasm.py`, Spielprogramme: `spemods.py` |
| Neue Fassung bauen | `patch/mkpatch.py`, `play.sh` (sauber), `make.sh` (mit Messwerkzeug) |

Braucht eine Aufgabe Eingabedaten aus dem laufenden Spiel (Objektlisten, Strahlen, Befehlslisten), beschreibt der Agent genau, welche Adressen und Längen er an welcher Stelle braucht. Aufgenommen wird das gesammelt von der leitenden Sitzung.

## Regeln für neuen PPE- und SPE-Code

- Ergebnisse Bit für Bit wie das Original oder eine begründete Ausnahme. Nichts Sichtbares entfernen, keine Einstellungen der Bildqualität ändern.
- Jede geänderte Stelle mit altem und neuem Wort angeben, `mkpatch.py` vergleicht das alte Wort. Eigener Code nur in die Codehöhle, Daten hinter die eigenen Daten.
- Importstellen: r2 bei 40(r1) sichern, sonst hängt das Spiel. Sperren 5ad828/5ad8cc nie entfernen. `vmr` kennt der Assembler nicht (`vor d,s,s`).
- Keine Spieldateien und keine Pfade dieses PCs in das Repo.

## Regeln am gemeinsamen PC

- Agenten starten RPCS3 nicht selbst, auch nicht über `make.sh`, `play.sh` oder `test/*.sh`. Das macht die leitende Sitzung, eine nach der anderen. Vorher prüfen, ob ein Prozess läuft, dessen Name mit `rpcs3` beginnt (die andere Sitzung benutzt `rpcs3hc.exe`), und nur den eigenen beenden.
- Fremde Ordner und Prozesse in Ruhe lassen: `@RPCS3_B@-HC`, `pctime.exe`, Python-Prozesse der anderen Sitzung. Zeiten am PC nie mit der Uhr messen, sondern mit den gezählten Takten des Nachbaus.
- Der PC verliert bei jedem beendeten Programm etwas Speicher: wenige, dafür längere Programmläufe.
