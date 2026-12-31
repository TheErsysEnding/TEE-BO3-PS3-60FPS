# ppcrun: runs functions of the game on the PC

`ppcrun.c` is an interpreter for the PPE (64 bit registers, 32 bit addresses, big endian, FPU, VMX, the Cell instructions lvlx/lvrx/stvlx/stvrx, ldbrx/stdbrx, 128 byte dcbz).
`ppcrun.py` is its driver (module and shell). It compiles the C part by itself (gcc in WSL) into `build/wf1/replay/bin/`. Nothing here talks to the console.
Use it to prove that a new function does exactly the same as the old one, and to count what it costs. About 800 to 1000 million instructions per second, 50 million with the cost model.

## Shell
    python ppcrun.py run  985658 r3=40000000 r4=8 map=40000000:0x10000 snap=C:/.../folder      result, changed memory
    python ppcrun.py cmp  5f4288 dc9550 snap=... r3=... ignore=30a00000-30a01000 ret=r3,f1        old against new, exit code 1 when different
    python ppcrun.py cmp  5ee584 snap=... elf=@BO3@/input/EBOOT.elf elf2=@BO3@/build/patch/zm_all10.elf       the same function in two programs
    python ppcrun.py cost 985658 snap=... warm=1 by=why                                       cycles of the model (by=fn, why, edge, addr, block; model=game or alone)
    python ppcrun.py mksnap folder dd0000=dump1.bin 30400000=dump2.bin r3=30a00000            makes snap.json out of raw dumps
Numbers: `0x..`, everything with a-f and everything with 8 digits is hex (30400000 = an address), other digits are decimal; the function and addresses in map=, ignore=, hook= are always hex. The first line of the output shows the registers as they were understood. `skipjobs` skips waiting for SPE jobs, `quiet` answers every unknown system function with 0, `thread=server` takes the stack of that thread.
Default program: `build/patch/zm_all10.elf`.

## Module
    import sys; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c')      # ppcrun.ORIG = the original; snap can be left out
    m.map(0x40000000, 0x10000); m.wf(0x40000000, 1.0, 2.0); m.w32(0x40000010, 5); m.write(addr, bytes)
    r = m.call(0x985658, 0x40000000, 8, f=(1.5,), v={2: (1.0, 0.0, 0.0, 1.0)}, regs={'r14': 7})
    r.r3, r.f1, r.regs.v[2], r.n (instructions), r.ext (calls to the system), r.abi (registers that were not restored)
    m.changed()                                         # [(address, old bytes, new bytes)], without the stack
    m.reset()                                           # memory back to the start; m.keep() makes the present state the start
    sym = m.loadcode(['new.S', 'new.c'], 0x41000000)    # compiled with ppu-gcc for this address
    print(m.compare(0x985658, sym['new'], 0x40000000, 8, ignore=[(0x40000100, 0x40000200)], ret=('r3', 'f1')) or 'equal')
    n, bad = m.check(0x985658, sym['new'], cases)       # thousands of cases quickly; case = {'args': (..), 'f': (..), 'v': {..}, 'mem': {address: bytes}}
`ppcrun.compare2(A, B, fn, fn2, args...)` compares two machines with different ELF files, `m.overlay()` puts the new functions of a patched program next to the original ones.
`m.option('cleanstack')` for big comparisons: after every return everything below the stack pointer becomes zero. Otherwise structures that are copied with unused bytes in them differ as soon as new code uses the stack in another way (whole picture: 280 places, with this option 3 words, all stored addresses of the stack).
Registers without a value get a pattern like bad0bad0...; using them as address stops the run. Upper 32 bits of an address must be zero (as on the PS3), `m.option('strict', 0)` switches that off.

## Snapshots
Folder with `snap.json`: `{"regions": [["address hex", length, "file", offset], ...], "regs": {"pc", "lr", "ctr", "cr", "xer", "msr", "vrsave", "r0".."r31", "f0".."f31" (64 bit hex), "v0".."v31" (128 bit hex)}}`.
Files are only looked up where they are needed, 200 MB of snapshot cost nothing. Program segments get whole pages of 64 KB like on the PS3: the free room behind our own code (dca620..dd0000) can be used for tests. `m.mapped(address, bytes)` tells whether there is memory. The program text and the function descriptors always come from the ELF file, the data from the snapshot; `r20` and `fire` also hold the text of the measuring build that ran: only with `Machine(elf, snap=.., text=True)`.
These snapshots are not from one single moment: a thread was still busy with the string table of the scripts while the memory was copied (its free list ran in a circle, or free entries were marked as used; the server frame of `fire` then hung at 1ad2ec). This table is put in order when a snapshot is loaded (`m.repaired` = corrected entries). Other tables may have the same problem.
With registers in the snapshot every call starts from them, `m.go(m.start(None))` runs on from the recorded pc.
Without registers (`logs/snap/r20c` quiet, `logs/snap/fire` constant fire) calls get a stack of their own and the thread memory of the main thread. `m.thread('server')` or `m.thread('main')` = on the real stack of this sleeping thread.
Real calls out of the game: a whole server frame (r20c 10.6, fire 7.5 million instructions, 0.2 s) and a whole picture of the main thread (scene, HUD, menus, sound commands; 5.9 and 8.1 million). Every function in them can be watched with hooks (`trace=True, args=..` or `py=`):

    m.thread('server'); m.quiet()
    r = m.call(0x328340, m.r32(0x1744a00 + 2412) + 50)  # G_RunFrame(level time + 50)

    m.thread('main'); m.skipjobs(); m.quiet(); m.write(0x1238f8c, b'\0'); m.hook(0x9653f4, ret=0)       # 9653f4 puts jobs into the queue: nobody is there to take them out, r20c would run out of queue memory
    x = m.r32(0xe04b90) + 0x2f4c; m.w32(x, m.r32(x) + 20)       # 20 ms of game time have passed since the last picture; without this the time stands still and much work is skipped
    m.option('tb', int((m.r32(0x22c7ba0) + m.r32(0x212b0c0) + 25) * 1000 * 79.8)); r = m.call(0x1e4de4)       # clock: 25 ms after the last picture
Without the hook on 9653f4 r20c ends after 4.9 million instructions in the error path of the game (out of memory, trap at d4a2c8), and fire waits behind 41046c forever for the worker threads (3c72fc, system call 114). A run that takes minutes is nearly always such a waiting loop with an answer in Python in every turn: use `limit=` and look at `m.where(r)`.
What the SPE jobs and the other threads would have done is missing. Single parts: 16b87c(0) animation time, 437278() and 437560() texture round, d5d68(0) markers, 53deb4(0) and 53d948(0) HUD, e44ac for groups of objects (see `t_parts.py`).
`python build/wf1/replay/t_frame.py [r20c|fire]` compares both and these parts in the original and in version 19: equal in both snapshots (picture: 0.2 million instructions of new code).

## When a run stops
`call` throws `RunError` with the reason, the address, the chain of functions and r3..r6 (`check=False`: returned in `r.stop`, `r.msg`, text with `m.where(r)`). Reasons: ret (normal end), addr (stop address or an imported function without an answer), syscall, fault (memory that does not exist), illegal, trap, limit, jump, handler.

## Replaced functions, imports, system calls
    m.hook(0x5ee584, ret=0)                             # returns 0;  void=True: returns and leaves r3
    m.hook(0x5ee584, py=lambda m: m.regs.r[4] & 1)      # own answer; m.regs, m.read, m.write, m.call are usable; return 'original' to run the original after all
    m.hook(0x5ee584, to=sym['new'])                     # runs the new code instead (also with the callers of the original)
    m.hook(0x5ee584, trace=True, args=3)                # only notes the call (address and 3 arguments); compare() compares these lists
    m.hook('cellFsRead', ret=0); m.syscall(141, ret=0)
    m.skipjobs()                                        # 192ec and 61e640 return at once: what the SPE jobs would have calculated is missing then
    m.quiet()                                           # everything without an answer returns 0; m.seen = [(name, r3..r8, called from)] tells which ones
Ready: lwmutex lock/unlock/trylock/create/destroy, lwcond signal/wait, cellSyncMutex, thread id (the real one of `m.thread(..)`: the game asks whether it is the main thread), system time, controller (connected, nothing new); system calls yield, usleep, event flags, semaphores, mutexes, time. All other imports stop with their name.
The clock (`mftb`, system time) moves one step per question; `m.option('tb', ticks)`, `tbstep`, `tbmode` (1 = out of the instruction count, 2 = out of the cycles of the model).
`m.option('scfail', n)` lets every n-th stwcx. fail. `m.option('track', 1)`, later `m.wasread()`: which memory was read, so what a snapshot must contain.
Handlers in C, for calls that come millions of times: `m.plugin('my.c'); m.hook(address, c='my_copy')`. The file starts with `#define PLUGIN` and `#include "ppcrun.c"`; what it may use stands there under PLUGIN, example `build/wf1/replay/my_handlers.c`.

## Counting and the cost model
    m.option('mode', 1); m.call(...); p = m.profile(); p.show(40, 'fn')        # mode 1 counts instructions (p.addr, p.fns, p.edges, p.functions(), p.blocks()); m.clearprofile()
    r = m.cycles(0x5ee584, 1, 2, warm=1)                # mode 2: empty caches, warm calls first, then the measured one: r.cyc, r.n; p = m.profile(); p.show(20, 'why'); p.causes(fn)
    m.option('mode', 2); m.option('coldcache'); total = sum(m.call(f, *a).cyc for a in real_calls)      # many different calls in a row
    m.costs('alone'); m.costs('game'); m.costs(lhs=60)  # set of numbers; every single number can be changed
Old against new: run the same real calls through both, in both sets, once with `warm=1` and once with `warm=0`; believe only what all four show. cycles / 3.2e6 = ms.
**Forecast: saving = recorded time of the old function (prof.py) x (1 - cycles new / cycles old).** The share is much more reliable than the absolute time. Test with four finished parts whose gain was measured on the console afterwards (`build/wf1/replay/t_parts.py`, also an example of how to load a part), ms per picture:

| part | forecast | measured |
|---|---|---|
| anim (16b87c) | 0.50 to 0.54 | 0.58 +- 0.22 |
| texr (437278, 437560) | 0.33 to 0.35 | 0.42 +- 0.22 |
| post (e44ac) | 0.62 | 0.52 +- 0.16 |
| copy (8 loops) | 0.17 to 0.18 | 0.31 +- 0.08 |

What the model does: two instructions start together only when they lie in one pair of words (address divisible by 8) and need different units (integer, load/store, branch; FPU/VMX behind a queue); results are usable after a latency, later when an integer result becomes an address;
a load behind a store to the same bytes waits until the store is through (load-hit-store); L1I 32 KB 2-way, L1D 4-way write-through, L2 8-way write-back, lines of 128 bytes, 8 misses at a time, 64 pages of 4 KB in the ERATs; branches: 4096 counters of 2 bits chosen by address and history, 4 return addresses, jumps through ctr are never predicted;
a compare of the FPU/VMX (fcmpu, vcmp.) needs long to a branch; microcoded instructions (shifts by a register, lha/lwa, record forms like add. or rlwinm., lmw/stmw, mtcrf with several fields) stop everything; sync, lwarx, stwcx. have fixed prices. All numbers with their origin stand in `ppcrun.c` at `PARAMS`.
What it does not know: the other hardware thread as such (only its average effect in the numbers), the exact grouping rules of the VMX unit, the TLB, DMA of the SPEs, prefetch streams (dcbt with TH), replacement tricks of the caches.

- `game` (start value): found by making the model agree with 58,000 recorded program counters of the server thread (k1, k0, version 19), while the same server frame ran here. So these are cycles of a thread that shares the processor with the busy other thread: 11 cycles per instruction on average, a cache for itself of only 16 KB (L1D) and 128 KB (L2).
- `alone`: documentation numbers for a thread that has the processor for itself, not checked against the console. 2.7 times faster on the server frame.
- Agreement of `game`: whole server frame 118.4 million cycles, recorded 117.3; functions: correlation 0.93, the middle half of the 119 biggest lies between 0.85 and 1.37 times the recording; inside of a function the instructions that wait are the right ones (`build/wf1/replay/side.py` shows both side by side).
  The scale assumes that the recorded frames do as much work as the replayed one. Functions of the main thread, never used for the numbers (model / recorded ms per picture): 16b87c 0.82 / 0.95, 53d948 1.03 / 1.06, 53deb4 0.63 / 0.57, 437560 0.08 to 0.13 / 0.14, d5d68 0.84 / 0.52, 437278 0.50 / 0.29. So the absolute time of a single function can be wrong by a factor of 1.7 (the second thread is not always busy while the main thread works).
  Whole picture of the main thread (`build/wf1/replay/t_picture.py`): model 17.9 ms (r20c) and 24.2 ms (fire), recorded 17.9 and 20.1; but 4 ms of the recorded time are in functions that do not run in the replay (work of SPE jobs and other threads is missing, a few functions get fewer calls). For the functions that ran in both, `game` is 1.2 (quiet) to 1.5 (fire) times too high and `alone` half as long as the recording; correlation of the functions 0.77. So use the share old/new, not the absolute time.
- Names in `show(.., 'why')`: issue = waiting for the turn and the partner, latency = result of an integer/FPU/VMX instruction, load = load that hits, unit = unit busy or microcode, jump = taken branch, call, return, wrong = wrongly predicted, text = program text not in L1I, L2 / memory = data from there, page = page not in the ERAT, LHS = load behind a store, sync, agen = integer result used as address, compare = FPU/VMX compare before a branch.

## How exact is it
Compared bit by bit (scripts in `build/wf1/replay/`, all with 0 differences): every instruction with random and nasty inputs against an independent model in Python (`t_ops.py`, 456 forms), random C functions compiled by ppu-gcc in six ways against the same functions on the PC (`t_c.py`, 144 programs, 25 million bytes of results),
branches, traps, hooks, reservations (`t_misc.py`), functions of the game original against own version (`t_game.py`), `src/stattest.py` with the same calls and instruction counts. All instructions that occur in the program are there except `fnmadd.`, `attn`, `mulhhwu`, `dozi`, `sraiq`: these are only data between the functions (`cover.py`).
Known limits:
- fres, frsqrte, vrefp, vrsqrtefp, vexptefp, vlogefp: the bits of the PS3 are not known to the PC. Until the table file `src/ppc/estimates.bin` exists (next section) they give the correctly rounded result (better than the PS3), so results behind them can differ from the console in the last places; old and new code are still treated the same. The program uses only the first four; vexptefp and vlogefp keep the rounded result, exact only at the places where a rounded result is a fact (whole powers).
- FPSCR: rounding mode and the compare/result class work, exception bits are not collected. Upper halves of mulhw, mulhwu, divw, divwu, fctiw(z), mffs are undefined on paper; here they are what the handbook of the Cell suggests.
- VMX works with small numbers as zero (like the game sets it), the flush of results happens after rounding.
- Only one thread: memory never changes behind the back of the function, SPE jobs do not run.

## Programs for the console (only the leading session runs them)
`build/wf1/replay/console/`: `est.c` records the answers of the estimate instructions, `self.c` runs 569 instruction forms with random and special inputs, `tim.c` measures 154 small loops. `python bench.py build` compiles them for the free room behind our own code (est, self at dcd000, tim at dcb000; `BENCHAT=hex` moves them).
In the running match, with the open connection f:

    import sys; sys.path.insert(0, '@BO3@/build/wf1/replay/console'); import bench
    for name in ('est', 'self', 'tim'): bench.console(f, name, '@BO3@/logs/bench')        # loads the program, `mcall`s its parts, fetches the results; main thread stands still for at most about 1 s per call

Afterwards on the PC:

    python bench.py est  @BO3@/logs/bench/est-*.bin       makes src/ppc/estimates.bin (used by every new Machine) and checks it with other random numbers
    python bench.py self @BO3@/logs/bench/self-*.bin      every answer of the real processor that differs from ppcrun, by instruction
    python bench.py tim  @BO3@/logs/bench/tim-*.bin       measured cycles next to the numbers of the model
All three have run in the interpreter only (`t_console.py` plays the console, `t_est.py` a made-up processor with known tables). They write only into memory they get from the system and on the stack.
