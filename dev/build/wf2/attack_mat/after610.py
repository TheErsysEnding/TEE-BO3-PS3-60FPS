"""who uses the memory 610000..64c000 of the chip behind the last glow pass (as picture or as target) until the end of the recording"""
import sys, struct; rec = sys.argv[1]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/mem']
from frame import Mem, walk, starts
F = Mem(rec); R = {}; hit = None; past = 0; n = 0; U = []; T = {}
for a, k, v in walk(F, starts(F)[0]):
    if not isinstance(k, int): continue
    me = k & 0xfffc
    if me == 0x1808 and v[0]:
        n += 1; tg = R.get(0x210); T.setdefault((past, tg), 0); T[past, tg] += 1
        for u in range(16):
            o, f, c = R.get(0x1a00 + 32 * u), R.get(0x1a04 + 32 * u), R.get(0x1a0c + 32 * u)
            if o is not None and c is not None and c >> 31 and f & 3 == 1 and 0x610000 - 0x1000 <= o < 0x64c000: U.append((past, n, '%x' % a, u, '%x' % o, '%x' % f, 'target %x' % tg, 'program %x' % R.get(0x8e4)))
        if tg == 0x64c000 and R.get(0x1a00) == 0x610000: past += 1
    for i, x in enumerate(v): R[me if k & 0x10000 else me + 4 * i] = x
print(rec, n, 'draws; draws with a texture unit there:'); [print('  ', u) for u in U]
print('targets after the last glow pass:', {'%x' % (t or 0): c for (p, t), c in T.items() if p >= 2})
