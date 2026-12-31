# Hier geht es weiter (Stand 2026-12-31, 04:08, wegen Nutzungslimit geordnet angehalten)
Alle Agenten und Messreihen sind gestoppt. Einzelheiten jedes Teils: `build/wf2/READY.md` (Grafik), `build/wf1/READY2.md` (Prozessor), `TECHNIK.md`.

## Gemessen, Gesamtfassung bo3zmt36s (Runde 20, volle Horde)
700/850: ruhig 60,1 FPS, Dauerfeuer 56,2 (Version 19: 51,2 / 38,3; Original 38,8 / 28,6). 500/650: ruhig 55,9, Dauerfeuer 48,7 (Version 19: 43,2 / 36,1; Original 32,4 / 27,1).
Ordner `PS3/Zombies 20 Gesamt D` (mit Messwerkzeug), ELF `build/patch/zm_t36s.elf`, Rezept `build/live/t36a.json`. Noch KEINE fertige Version 20: Neustarts, zweite Karte, Tod und neues Match, Dauerlauf (`soak.py 60`) fehlen.

## Seitdem gemessen
- **Eigene Dreieckslisten (models)**: Standbild 500/650 -1,06 ms ruhig, -0,91 Feuer; im laufenden Spiel ruhig 17,81 -> 17,23 (-0,58), Feuer -0,39 +- 0,21. ABER mit freiem Chip kosten sie den Prozessor im Feuer +1,03 +- 0,22 ms, die Selbstschaltung "auto" noch +0,67: sie muss bei freiem Chip ganz abschalten. Vor dem Einbau noetig: (1) am Ende von r_draw_lit alle sechs Merker zuruecksetzen (attack_flat 04:05, eine Zeile: dma 24580, c0 Byte), sonst kann das Spiel stehen bleiben; (2) ROOM 35c000 -> 32c000 (attack_mat 04:00); (3) Selbstschaltung.
- **Fertig gerechnete Materialprogramme (fpload)**: Waende +0,20 ms LANGSAMER, raus.
- earlybench und boundsbench (Zeilen 192 und 193) sind NICHT gemessen: beide brachen ohne Aenderung ab, weil der Chipspeicher cdf7a000 in Fassung D belegt ist. Vor dem naechsten Lauf in `build/wf2/mem/cmdbench.py` einen freien Platz waehlen.

## Bereit, aber noch nicht gemessen (Reihenfolge in `logs/queue_0407_rest.txt`, Zeilen 194 ff.)
Effektprogramme (spe_fx/final2), Physik (spe_phys/final), shcopy, map + pbox, np2, Zeilenspeicher der Zeichenprogramme (spe_draw/cache), Wandprogramme (spe_ents live2/live3), neuer Auftragskern take/kn (r2_server, noch ohne Gegenpruefer), nd + Regen + Merkmale, Figurenlisten v4, Lampen, near, rep + glow1, down, Schatten in Weltform.
Weiter messen: Fassung D auf die Testkonsole, `newbase.sh` bis FERTIG, dann `cp logs/queue_0407_rest.txt logs/queue.txt` und `BUILD=bo3zmt36s sh conq.sh 193`.

## Bauen
- `build/live/v20/try.sh NAME` baut alles Wartende zusammen (`NOT=lamps,...` laesst Teile weg), passt mit 10 KB Rest. **`zm_tall.elf` / `zm_talls.elf` NIE laden**: das Lampenteil schreibt dort ueber seinen eigenen Code. `addparts.py` lehnt diese Form jetzt ab.
- Offene Reparaturen: lamps (Wort 0 = 0 muss "an" heissen, kein "final"), nd (Listen 3, 4, 5, 10, 11, 12 mit abfragen, attack_nd 03:56), Dreieckslisten (oben).
- Schon eingebaut in `mkparts.py`, aber noch nicht in Fassung D: cache2 ohne die drei Worte dbb424 dbb484 dbb4ac (attack_cache). **Fassung D hat diese drei Worte noch.**
- Endfassung am besten im selben Aufbau wie die Messfassung (all7), dann ist genau das Getestete drin.

## Nachtrag zu den letzten Meldungen (04:05)
- Dreieckslisten: mit ihnen brauchen die Zeichenauftraege im Feuer 25,1 statt 16,2 ms SPE-Zeit je Bild (spe_draw, am PC gerechnet), daher der Verlust bei freiem Chip. Der Zeilenspeicher von spe_draw holt davon 3,1 ms zurueck: beide zusammen messen, auch mit `clip 1 8 8`.
- Zeile 215 der Messreihe (Auftraege anhaengen) ist veraltet: r2_servers Zeile von 04:05 in `build/wf1/READY2.md` nehmen (d5d000).
- Angehaltene Agenten: Auftraege unter `workflows/scripts` (auch in der Sicherung), letzter Stand je Agent auf den beiden Meldetafeln. Nicht fertig geprueft: spe_fx/final2, spe_phys/final, spe_draw/cache, spe_ents, take/kn, nd, Dreieckslisten, near.

## Konsolen und Pause
- TEE ist ab dem 2026-12-31 im langen Urlaub, beide PS3s sind dann AUS. Weiter geht es erst, wenn TEE zurueck ist und es sagt, auch mit Agenten. Adressen danach neu erkennen.
- .101 (Testkonsole): am 31.12. um 04:08:47 sauber beendet, XMB, 500/650. Seit 04:09 liegt dort die saubere Version 19 (`PS3/Zombies 19 Zum Spielen`).
- .107 (TEEs Hauptkonsole, 900/1000): Version 19 mit Messwerkzeug seit 01:12. TEEs Messwerte sind gesichert: `logs/user107_tee107_0408.txt` (430 KB), noch NICHT ausgewertet. Erster Schritt nach dem Urlaub: auswerten und TEE berichten.
- Sicherung der eigenen Arbeit: `@BO3@-sicherung/bo3_2026-12-31.zip`, gebaut mit `src/sichern.py 2026-12-31` (ohne die grossen Speicherabbilder, gleiche Festplatte; enthaelt Teile des Spiels, nie weitergeben).
