# ppcrun: runs functions of the game on the PC

`ppcrun.c` is an interpreter for the PPE (64 bit registers, 32 bit addresses, big endian, FPU, VMX, the Cell instructions lvlx/lvrx/stvlx/stvrx, ldbrx/stdbrx, 128 byte dcbz).
`ppcrun.py` is its driver (module and shell). It compiles the C part by itself (gcc in WSL) into `build/wf1/replay/bin/`. Nothing here talks to the console.
Use it to prove that a new function does exactly the same as the old one, and to count what it costs.

## Shell
    python ppcrun.py run  985658 r3=40000000 r4=8 map=40000000:0x10000 snap=C:/.../folder      result, changed memory
    python ppcrun.py cmp  5f4288 dc9550 snap=... r3=... ignore=30a00000-30a01000 ret=r3,f1        old against new, exit code 1 when different
    python ppcrun.py cmp  5ee584 snap=... elf=@BO3@/input/EBOOT.elf elf2=@BO3@/build/patch/zm_all10.elf       the same function in two programs
    python ppcrun.py cost 985658 snap=... warm=1 by=fn                                        cycles of the model (by=fn, edge, addr, block)
    python ppcrun.py mksnap folder dd0000=dump1.bin 30400000=dump2.bin r3=30a00000            makes snap.json out of raw dumps
Numbers with 0x or only decimal digits are read as usual, everything with a-f as hex. `skipjobs` skips waiting for SPE jobs. Default program: `build/patch/zm_all10.elf`.

## Module
    import sys; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
    m = ppcrun.Machine(ppcrun.BASE, snap='folder')      # ppcrun.ORIG = the original; snap can be left out
    m.map(0x40000000, 0x10000); m.wf(0x40000000, 1.0, 2.0); m.w32(0x40000010, 5); m.write(addr, bytes)
    r = m.call(0x985658, 0x40000000, 8, f=(1.5,), v={2: (1.0, 0.0, 0.0, 1.0)}, regs={'r14': 7})
    r.r3, r.f1, r.regs.v[2], r.n (instructions), r.ext (calls to the system), r.abi (registers that were not restored)
    m.changed()                                         # [(address, old bytes, new bytes)], without the stack
    m.reset()                                           # memory back to the start; m.keep() makes the present state the start
    sym = m.loadcode(['new.S', 'new.c'], 0x41000000)    # compiled with ppu-gcc for this address
    print(m.compare(0x985658, sym['new'], 0x40000000, 8, ignore=[(0x40000100, 0x40000200)], ret=('r3', 'f1')) or 'equal')
    n, bad = m.check(0x985658, sym['new'], cases)       # thousands of cases quickly; case = {'args': (..), 'f': (..), 'v': {..}, 'mem': {address: bytes}}
`ppcrun.compare2(A, B, fn, fn2, args...)` compares two machines with different ELF files.
Registers without a value get a pattern like bad0bad0...; using them as address stops the run. Upper 32 bits of an address must be zero (as on the PS3), `m.option('strict', 0)` switches that off.

## Snapshots
Folder with `snap.json`: `{"regions": [["address hex", length, "file", offset], ...], "regs": {"pc", "lr", "ctr", "cr", "xer", "msr", "vrsave", "r0".."r31", "f0".."f31" (64 bit hex), "v0".."v31" (128 bit hex)}}`.
With registers in the snapshot every call starts from them (r1, r13, other registers), `m.go(m.start(None))` runs on from the recorded pc.
Files are only looked up where they are needed, 200 MB of snapshot cost nothing. The program itself (text and start data) comes from the ELF file, the snapshot is laid over it.

## When a run stops
`call` throws `RunError` with the reason, the address, the chain of functions and r3..r6 (`check=False`: returned in `r.stop`, `r.msg`, text with `m.where(r)`). Reasons: ret (normal end), addr (stop address or an imported function without an answer), syscall, fault (memory that does not exist), illegal, trap, limit, jump, handler.

## Replaced functions, imports, system calls
    m.hook(0x5ee584, ret=0)                             # returns 0;  void=True: returns and leaves r3
    m.hook(0x5ee584, py=lambda m: m.regs.r[4] & 1)      # own answer; m.regs, m.read, m.write, m.call are usable; return 'original' to run the original after all
    m.hook(0x5ee584, to=sym['new'])                     # runs the new code instead (also with the callers of the original)
    m.hook(0x5ee584, trace=True, args=3)                # only notes the call (address and 3 arguments); compare() compares these lists
    m.hook('cellFsRead', ret=0); m.syscall(141, ret=0)
    m.skipjobs()                                        # 192ec and 61e640 return at once: what the SPE jobs would have calculated is missing then
Ready: lwmutex lock/unlock/trylock/create/destroy, lwcond signal/wait, thread id, system time; system calls yield, usleep, event flags, semaphores, mutexes, time. All other imports stop with their name.
Handlers in C (for calls that come millions of times): `m.plugin('my.c')`, see the example at the head of ppcrun.c.

## Counting
    m.option('mode', 1)                                 # 0 = only run, 1 = count, 2 = cost model
    m.call(...); p = m.profile(); p.show(40, 'fn')      # p.addr, p.fns, p.edges, p.functions(), p.blocks(); m.clearprofile()
