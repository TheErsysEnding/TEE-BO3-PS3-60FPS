# all SPE programs: event channels, interrupts, jumps into the kernel (< 4000)
import sys, struct, json; sys.path.insert(0,'@BO3@/src')
from elfppc import Elf
e = Elf('@BO3@/build/patch/zm_all10.elf')
P = json.load(open('@BO3@/build/wf1/spe_lib/programs.json'))
P = {k:(int(a,16),z) for k,(a,z) in P.items()}
P['KERNEL'] = (0xb0a100, 0x1c50)
for n,(a,z) in sorted(P.items()):
    base = 0x4000 if n!='KERNEL' else 0xa00
    o = e.o(a)
    if o is None: print(n, 'no'); continue
    w = struct.unpack_from('>%dI' % (z//4), e.f, o); R = []
    for i,x in enumerate(w):
        pc = base + 4*i; op11 = x >> 21; ch = (x >> 7) & 127; op9 = x >> 23
        if op11 in (0x00d,0x10d,0x00f):
            nm = {0xd:'rdch',0x10d:'wrch',0xf:'rchcnt'}[op11]
            if ch in (0,1,2,11,7,8,14,15) and not (nm=='rdch' and ch==8): R.append('%x %s ch%d' % (pc, nm, ch))
        if op11 in (0x1a8,0x1a9,0x1aa,0x1ab,0x128,0x129,0x12a,0x12b) and (x >> 18) & 3: R.append('%x int-branch %08x' % (pc, x))
        if op11 == 0x1ab: R.append('%x bisled %08x' % (pc,x))
        if op9 in (0x64,0x66,0x42,0x40,0x46,0x44):
            t = pc + ((((x >> 7) & 0xffff) ^ 0x8000) - 0x8000)*4
            if t < base or t >= base + z: R.append('%x OUT %08x -> %x' % (pc, x, t & 0x3ffff))
        if op9 in (0x60,0x62): R.append('%x ABS %08x -> %x' % (pc, x, (x >> 7 & 0xffff)*4))
    print('%-32s %x %d' % (n, a, z), '|', len(R), R[:12])
