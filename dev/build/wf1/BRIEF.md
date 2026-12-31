# Common brief for all agents (BO3 PS3 performance patch, processor part)

Goal: Call of Duty: Black Ops III on PS3 (BLES02166 1.07, Zombies, offline) reaches 16.7 ms per picture. Now, in round 20 with a full horde at 700/850 MHz: 19.5 ms without fire, 26.1 ms with constant minigun fire.
The PPE (Cell PPU, 3.2 GHz, in-order, 2 hardware threads, 32 KB L1I + 32 KB L1D, 512 KB L2 shared by code and data of both threads, 128 byte lines) is full. Every saved cycle on ANY game thread counts, main and server thread most.
Nothing visible or audible may change. Results must be bit-identical or the exception must be argued with numbers.

Read first: `@BO3@/TECHNIK.md` (German; all addresses, measurements, traps). The executable is `@BO3@/input/EBOOT.elf` (original) and `@BO3@/build/patch/zm_all10.elf` (our version 19 = base for all new work). 32 bit pointers, 64 bit registers, big endian, TOC in r2, function descriptors (.opd at dd40d0, size 15d90) = {entry, toc}.

## Hard rules
1. NEVER contact the console or any network address (192.168.x.x), never run RPCS3. Many tools in `@BO3@/src` talk to the running game (docstring says "running game/match", they import ps3, remote, abw, ab2 or call ftp()/send()): do not run those. Only the leading session uses the console.
   Never run make.sh, play.sh, test/*.sh, up.py, autorun.py.
2. Write only into your own folder `@BO3@/build/wf1/<your key>/` and into the deliverable files named in your task. Do not change any other existing file (not TECHNIK.md, not the patch sources, not the repo, not memory notes). No git commands. Do not start other agents.
3. This PC keeps about 1 MB for every finished shell call and has only about 4 GB of free RAM for all agents together. So: few process starts, loops inside ONE python script, no background jobs, no process above 700 MB, at most 2 compiler/simulation processes at a time. Set PYTHONIOENCODING=utf8. Python 3.12 with numpy and numba is there (no unicorn, no internet downloads, do not install anything).
4. C tools: x86 gcc and `/usr/local/ps3dev/ppu/bin/ppu-gcc` (also ppu-as, ppu-objdump, ppu-objcopy) live in WSL: `MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/... && ..." </dev/null`. gcc of ps3dev does not know `vmr` (use vor d,s,s).
5. Text files with LF line ends (python: newline='\n'). Comments in code in plain simple English.
6. Be honest: separate measured facts, facts proved from the code and estimates. Say what you did not check. A small correct result is worth more than a large unproven one.

## Tools that work offline (in @BO3@/src)
- `python d.py from to` disassembly of the measured program (hex, no 0x; simplified, prologue/epilogue removed); `python sh.py from to` plain disassembly; `callers.py addr`, `xref.py addr`, `strref.py addr`; `elfppc.py` (class Elf: starts, fend, calls).
- Samples: `logs/zm6/<name>.prf/.prj`, 26 words per thread and sample (PC, LR, frame chain). `python prof.py <name> <thread> self|incl|hot|tree <fn> [min ms]|fn <fn>|wait`; threads main server draw helper async sound. Newest: mgd = full horde with constant fire, mgd0 = same without fire (both main server draw async sound), j1_none/j1_hit = one zombie (also helper), mgc/mgc0 = horde with helper thread (older version), s5 = round 20 standing. `stall.py name thread [top] [fn]` = time spent waiting for data loads, `icache.py name thread` = time spent waiting for program code, `kids.py`, `who.py`, `order.py`, `race.py fnA fnB`, `lhs.py`, `waitload.py`, `waittree.py`.
- Own patch code: `src/patch/*.S, *.c`, builder `src/patch/mkpatch.py` (read it to see how parts are added).

## What was found today (reason for the layout work)
Time per picture the threads are awake, horde with fire / without fire:
| thread | awake | waiting for data loads | waiting for program code (first instruction of a line, function, jump target) |
|---|---|---|---|
| main | 26.7 / 20.4 ms | 10.4 / 7.7 | about 5.3 / 4.4 |
| server | 25.2 / 20.3 ms | 10.6 / 8.3 | about 6.1 / 5.0 |
Over all profiles 686,000 samples hit 79,000 different instructions in 5,558 functions (3.9 MB of code), 15,800 lines of 128 bytes. main and server together touch more than 1 MB of code lines per picture, only about 45 % of these lines are executed instructions. The PPE's address translation cache (ERAT) holds 64 entries of 4 KB each for code and 64 for data.

## The layout idea ("copy the hot code densely")
- The SPE programs at d15580..dc3600 are only data for the PPE. `src/layout/move.py` moves them into the unused third program segment (2ca0000...), proved to start on the console. Their old place, 712 KB = "the room", lies within the +-32 MB reach of every branch.
- `src/layout/relayout.py` (written by the leading session) copies chosen ranges of original code into the room in a chosen order. Every branch is adjusted: target inside a copied range -> the copy, otherwise -> the original code (which stays complete and valid). Conditional branches that leave the copy go through a pool of `b` instructions within 32 KB. If range B follows A and A ends with a conditional branch to B, the condition is inverted; an unconditional branch to the next range is dropped.
- At every possible entry point of copied code (branch targets, function entries, return points) the first original instruction becomes `b copy`; function descriptors point to the copy. So both versions are always equivalent and may be mixed at any time.
- Jump tables stay untouched at first (they lead to the original place, from where the `b copy` leads back).
- **Plan format** (`plan.json`): `{"ranges": [["d1e70","d1f04"], ...], "insert": [["16dee8", ["7c001a2c"], "why"], ...]}`. ranges = original code ranges [start, end) in hex, in the order in which they shall lie in the room, no overlap, each cut only at instruction borders. insert = words to put in front of the instruction at that original address on every path through it (only dcbt / dcbtst).
- **Map format** (`map.json`, written by relayout.py): `{"room": ["d15580","dc3600"], "map": [["newstart","newend","oldstart"], ...], "glue": [["newaddr", "kind"], ...], "insert": ["newaddr", ...], "old_changed": {"addr": ["oldword","newword"]}, "opd": {"addr": ["old","new"]}}`; map lists runs of copied instructions, glue lists added branches (kind "b" = added jump, "pool" = pool entry).
