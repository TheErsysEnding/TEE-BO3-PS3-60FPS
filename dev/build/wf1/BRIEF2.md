# Processor, round 2 (since 2026-12-31): common brief

Read this first, then `BRIEF.md` (hard rules, tools; its numbers are old), `part_format.md`, then your task sheet `r2_<key>.md`. German notes with all addresses: `@BO3@/TECHNIK.md`.

## Where we are
Complete build of version 20 on the console (all processor and graphics parts, 84 parts), Zombies round 20, full horde:
| build, clock | calm | constant minigun fire | limit |
|---|---|---|---|
| measuring layout, 700/850 | 16.7 ms = 60.0 FPS (limit of the game) | 21.7 ms = 46.2 FPS | fire: PROCESSOR |
| final layout, 700/850 | 16.7 ms = 59.9 FPS | 22.0 ms = 45.5 FPS (four rounds 20.6 21.1 22.6 23.7) | fire: PROCESSOR |
| measuring layout, 500/650 | 18.0 ms = 55.5 FPS | 22.1 ms = 45.3 FPS | calm: graphics chip (others work on it), fire: PROCESSOR |
Goal of this round: constant fire at 16.7 ms. So about 5 ms per picture have to go away on the critical path of the main thread, WITH NOTHING VISIBLE OR AUDIBLE CHANGED.

## Where the picture goes (samples v20_1, fire; v20_0 calm in brackets)
Picture with the profiler 23.8 ms (18.1). Main thread awake 18.1 (14.4), asleep 5.7 (3.7). Server awake 15.4 (10.3), helper 8.1 (7.9), sound 0.8, drawing thread 1.2.
Main thread: scene 16dee0 20.2 ms, of it drawing lists 41d668 7.9 (waits 2.86 at our L31 = asleep 1.76 + own jobs 1.09; 3e8240 1.71 = asleep 1.01 + own jobs 0.66; HUD in our `fill` 1.48), figures e48d0 3.0 + 0.5, physics 6753ac 2.55 (asleep 0.94), crosshair ray 113ae8 1.34, 1538a0 1.28, prediction 1197c8 1.12, 417d00 0.93.
Sleeps by what they wait for (logs/spewait_v20.txt, fire, about 65 us per round, 88 rounds per picture): fx_update_portalled 22.6 rounds, r_sceneents_* 18.9, r_dpvs_dynmodel 13.5 (12 of these jobs QUEUE behind fx_update_portalled and r_dpvs_static), nuge_physics 11.5, nuge_physics_collision 9.0, entity_offload_spu 8.0, fx_post_update 2.2.
Division of this round: r2_waitdraw (sleeps while the drawing lists are made), r2_waitscene (physics, figures), r2_rays (rays and boxes on both threads), r2_main (plain computing of the main thread), r2_server (server thread). Read the first lines of the other sheets so that you know the borders.

## What the base is
- Program: `build/patch/zm_t35s.elf` (measuring variant: own code d15580..d3ec80, SPE programs moved to 2ca0000, free code d3ed00..d65600 and d65680..dc3600, free work memory 2c9b900..2ca0000; 2c9ba00..2c9eac0 is used by the measuring tool spewait). Parts, their addresses and symbols: `build/patch/zm_t35s.parts.json`, sources frozen in `build/live/src_all19/`, config `build/live/all19.json` (key "places" of every part = [address, old word, new word]).
- A new part gives as "old word" the word of `zm_t35s.elf`. If you replace a function that one of our parts already replaced, take the source of that part, make a better one and say which part it replaces.
- Tools: `src/d.py`, `sh.py`, `callers.py`, `xref.py` read the ORIGINAL program; for our own code read the sources in src_all19 or disassemble zm_t35s.elf yourself (class Elf in elfppc.py takes a file name).
- The interpreter `src/ppc/ppcrun.py` (README.md there; mode 2 = cost model) runs functions, whole pictures of the main thread and whole server frames out of the memory snapshots `logs/snap/r20c` (calm) and `logs/snap/fire`. `build/wf1/lead/cleanall.py new.elf old.elf` runs both and compares all memory; `src/cpuprof.py config snap main|server set=1 n=40` prints a profile of one whole picture by function out of the interpreter.
- Recorded samples of the running game (build bo3zmt34m = final layout of the version before, nearly the same; 700/850, full horde): `logs/zm6/v20_0` (calm), `logs/zm6/v20_1` (fire). `BUILD=bo3zmt34m python prof.py v20_1 main incl|self|hot|wait|tree <fn> [min ms]|fn <fn>`, threads main server draw helper async sound. `mainwait.py v20_1 [min ms]` = where the main thread sleeps and who runs meanwhile. `coocc.py v20_1 <fn> <thread>` = what the main thread does while another thread is inside fn. The samples stand in 26 words per thread: program counter, return address, 24 levels of the call chain.
- `logs/spewait_v20.txt` = which jobs the threads wait for and what runs and queues on the SPEs meanwhile (recorded with spewait.py, calm and fire).

## What is known and must not be tried again
- Dense layout of the program, prefetch hints from outside (stubs), hardware thread priorities, other workers for existing jobs (five variants), `fill`, group E0CF40 to the front queue, stealing work by raising the helper's priority: no gain or slower. Physics groups E13894 and E138C4 in the front queue: gain, already in.
- Tricks around old code do not pay. What pays: doing LESS work (skip what has nothing to do, remember results that cannot have changed), and doing work in PARALLEL (main thread does something useful while SPE jobs run; jobs started earlier; a serial piece moved to an SPE or behind a wait).
- Microcoded instructions block both hardware threads (BRIEF/NEWS 17:30): avoid shifts by register, lha/lwa, record forms, mfcr, lmw/stmw in new code.
- A cache miss to main memory costs the thread about 400 to 600 cycles; L2 hit about 30 to 40. 512 KB L2 for everything. The two hardware threads share the core: every millisecond the server thread sleeps, the main thread runs about 1.5 times as fast.
- Anything that can change what the player sees, hears or what the game decides is not wanted, even if nobody would notice. Rounding differences must be argued with numbers.

## Rules for this round
1. BRIEF.md "Hard rules" hold: never contact the console or the network, never start RPCS3, never the word "upload" with partlive.py, write only into your own folder `build/wf1/<your key>/`, no git, no other agents, never end processes by name.
2. MEMORY: no process above 400 MB, set `OPENBLAS_NUM_THREADS=1` (numpy takes 520 MB otherwise), one heavy process at a time, no waiting loops. Other agents work on this PC too.
3. News of the leading session: `build/wf1/NEWS2.md` (read it now and then). Your finished parts: one line in `build/wf1/READY2.md` (append only): `HH:MM | key | part | what it does, places, expected gain, how to switch it, what was tested`. Requests for the console (a recording, a test of a loaded part): one line in `build/wf1/REQUESTS2.md` with the exact commands; the leading session runs them between its own measurements and writes the answer into NEWS2.md. A live part must lie at an address you have chosen in the free room above; name it.
4. Deliver parts one by one as soon as each is proven, best first. A small right part now is worth more than a large one tomorrow. Checkers will attack every part afterwards: write down your proof (who writes the fields you rely on, which threads and SPE jobs can interfere).
5. Do not wait for others. If two agents want the same function: the task sheet decides, otherwise the first line in READY2.md ("IN WORK: ...") wins.
