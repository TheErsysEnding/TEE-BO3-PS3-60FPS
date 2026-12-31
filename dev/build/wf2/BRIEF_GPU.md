# Common brief for all agents of the GRAPHICS CHIP round (BO3 PS3 performance patch)

Goal: Call of Duty: Black Ops III on PS3 (BLES02166 1.07, Zombies, offline) shows more pictures per second. At the clock of a normal console (chip 500 MHz, chip memory 650 MHz) the graphics chip (RSX: 24 pixel pipes, 8 vertex pipes, 8 ROPs, 256 MB GDDR3 with 128 bit) needs 23.3 ms per picture in round 20 with a full horde, WITHOUT ONE IDLE MOMENT. The processor side is no longer the limit there. Every tenth of a millisecond the chip works less is a tenth less per picture.
**The picture must stay the same** (TEE, the owner of the project: nothing is to be removed, no lower resolution, no weaker effects). Allowed: identical pixels, or differences of 1 to 2 steps of 255 in single pixels, proved with numbers. Everything visible is forbidden.

## Where the time goes (ms per picture, 960x720 pixels, full horde, chip fully busy; measured 2026-12-30 with version 19)
| step (index in cmdscan/cmdseq) | what | 500/650 calm | 500/650 constant fire | 700/850 calm |
|---|---|---|---|---|
| 15 "LIT_BSP" (in version 19 the FIGURES are drawn here, names of 15 and 17 are swapped) | figures, lit, 130,000 triangles | about 5.5 | about 3.5 | 4.07 |
| 17 "LIT" (in version 19 the WALLS) | world surfaces, lit | 2.81 | 3.65 | 1.95 |
| 45 post-processing (15 full screen passes incl. enlarging to 1280x1080) | | 3.22 | 3.29 | 2.27 |
| 8 sun shadow maps | 180,000 triangles, 2700 draws | 1.84 | 2.69 | 2.26 |
| 16 LIT_STATIC_MODEL | fixed models, 62,000 triangles | 1.94 | 2.15 | 1.36 |
| 36 EMISSIVE_FX | effects | 1.57 | 3.41 | 1.33 |
| 12 depth pass (scenery only, no figures) | 120,000 triangles, 2400 draws | 1.27 | 1.32 | 0.97 |
| 31 TRANS | transparent surfaces | 1.09 | 1.42 | 0.73 |
| 18 LIGHTMAP_BSP | | 0.76 | 0.83 | 0.62 |
| 14 DEPTH_HACK | the weapon in the hand | 0.73 | 0.72 | 0.51 |
| 9 lamp shadow maps | 36,000 triangles | 0.69 | 0.73 | 0.54 |
| 2D / HUD | | 0.64 | 0.71 | 0.49 |
| 23 Aufloesen 1 (copy of the scene for later passes) | | 0.42 | 0.42 | 0.31 |
| rest | | 0.7 | 0.6 | |
Pixel programs of the lit steps have about 100 instructions with 5 to 8 textures (see `python src/fphist.py hf0`).
Already in version 19: figures get their bones as constants (part fig), figures are drawn before the walls, working depth-cull limits (part rsx), effect programs shortened at patch time (part fpo in the SPE job r_shaderpatch) and at least 8 registers per pixel program. Read TECHNIK.md (German) lines 36 to 60, 140 to 175 and 337 to 451: all of this is explained there with addresses.

## Hard rules
1. NEVER contact the console or any network address (192.168.x.x), never run RPCS3. Many tools in `@BO3@/src` talk to the running game (they import ps3, remote, abw or call ftp()/send()): do not run those. Only the leading session uses the console; if you need a measurement or data, write a ready-to-run script or a config for it and say so in your answer (field console_test) or, while you work, one line in `build/wf2/REQUESTS.md`.
2. Write only into your own folder `@BO3@/build/wf2/<your key>/` and into the files named in your task. Do not change other existing files (not TECHNIK.md, not src, not the repo, no memory notes). No git commands. Do not start other agents.
3. This PC has little free memory (about 1 to 2 GB for ALL agents together) and keeps about 1 MB for every finished shell call: few process starts, loops inside ONE script, big files only with numpy.memmap / mmap, no process above 500 MB, at most 2 heavy processes at a time. Never end processes by name (pkill, taskkill, wsl --terminate): others run the same tools. Set PYTHONIOENCODING=utf8. Python 3.12 with numpy and numba is there, no downloads, no installs.
4. C tools: x86 gcc and `/usr/local/ps3dev/ppu/bin/ppu-gcc` (also spu-gcc under /usr/local/ps3dev/spu/bin) live in WSL: `MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/... && ..." </dev/null`.
5. Text files with LF line ends (python: newline='\n'). Comments in code in plain simple English.
6. Be honest: separate measured facts, facts proved from code or data, and estimates. Say what you did not check. A small correct result is worth more than a large unproven one.
7. What the patch may contain: our own code and changed words of the executable. It must NOT contain anything taken from the game's data files (programs, textures, tables). If a program or a data block of the game has to be changed, our code has to do it in the running game when the block has been loaded, or when the chip command for it is built.

## Data for work without the console
- `logs/zm6/hf0.cmd` (horde, no fire) and `hf1.cmd` (fire): all chip commands of one picture plus the finished pixel programs of that picture (chip memory cdfa0000, ce3a0000). Older: cs1..cs7.
- `logs/snap/frame1/frame.cmd` (from about 20:10 on; same form, 396 MB, open with mmap only): a whole picture in the frozen horde at the expensive place, with ALL memory the chip can reach: main memory 30000000 + 9300000 (offset 0 of the chip's main memory context) and chip memory c0000000 + f900000 (offset 0 of the local context): commands, vertex programs, vertices, indices, textures, picture memories, pixel programs. shot.png = the picture.
- `logs/snap/r20c`, `logs/snap/fire`: whole main memory of the running game for the PPE side (interpreter `src/ppc/ppcrun.py`, README there).
- The game's own SPE programs: `build/spe/*.bin/.txt` (list `src/spemods.py`), all in the executable `input/EBOOT.elf`; version 19 = `build/patch/zm_all10.elf`.
Game data stays on this PC, never copy it anywhere else.

## Tools that work offline (@BO3@/src)
- `cmdscan.py show rec` table per step; `cmdseq.py rec step [first draw] [draws]` raw commands with names and addresses; `cmddraw.py rec step [n]` draws with vertex formats; `passlist.py`, `passgroups.py`, `texuse.py` targets and textures per pass; `rtab.py` table of the picture memories (tile, compression).
- Pixel programs: `fpdis.py` (dec(bytes)), `fpasm.py` (ins(), prog(): writes them), `fpstat.py`, `fphist.py rec step...`, `fpopt.py` (parse(), fold()), `fpblob.py`; `src/spe/fpo.c` optimizer in C, `src/spe/fpotest.c` runs every program before/after with random inputs, `src/spe/fpow.c` the version on the SPE, `src/spe/fpo_spu.c`, `fpo_spuk.c`.
- Vertex programs: `vpdis.py rec step [k]`, `vpasm.py`, `vpheap.py` (all programs in the memory copies build/heap), `vpopt.py` (the part fig), `vpemu.py`.
- Code: `d.py from to` / `sh.py from to` disassembly of the PPE code, `callers.py`, `xref.py`, `strref.py`; SPE code `build/spe/fn.sh prog from to`. PPE patches: see any `build/wf1/*/part.json` (form explained in `src/partlive.py`), they can be switched on and off in the running game.
- Measured cost of single pixel instructions: `build/wf2/fpbench.txt` (from about 20:15 on; one cycle per pixel over the whole picture = 691200 / 24 / 500 MHz = 0.0576 ms).
- How the leading session measures: frozen scene (pause menu) with the horde, words of the program or of chip memory are switched every second, chip time per step or per picture, +-0.03 to 0.1 ms.

## What to hand in
Files in your folder, and an answer with: what costs how much and why (numbers), what you changed, the proof that the picture is the same, the expected gain in ms at 500/650, how to switch it on and off in the running game, what is still open. Everything that is ready goes as ONE line into `@BO3@/build/wf2/READY.md` (time | key | part | files | expected gain | proof).
