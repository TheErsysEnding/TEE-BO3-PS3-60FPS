"""regions.py frame1|frame2|frame3: everything the recorded picture writes into the chip's memory (colour and depth targets with the size of the scissor, clears, block copies, 2D copies) -> who touches the places that our parts keep from picture to picture:
lamp maps 17b0000..1baffff (lamps), colour cube 2e50000..2e6ffff (cube), small HUD pictures (clear3d), shortened glow 610000 / 64c000 (glow), program place c31dc600 (glow)"""
import sys, struct, collections; rec = sys.argv[1]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/mem']
from frame import Mem, walk, starts
F = Mem(rec); R = {}; T = collections.OrderedDict(); D = {}; n = 0
KEEP = {'lamp maps': (0x17b0000, 0x1bb0000), 'cube': (0x2e50000, 0x2e70000), 'glow 610000': (0x610000, 0x64c000), 'glow 64c000': (0x64c000, 0x688000)}
def note(kind, a, z, loc):
    if loc: return
    T.setdefault((kind, a), [n, n, 0, 0]); q = T[kind, a]; q[1] = n; q[2] += 1; q[3] = max(q[3], z)
subs = {}
for a, k, v in walk(F, starts(F)[0]):
    if not isinstance(k, int): continue
    me = k & 0xfffc; sc = me >> 13; m = me & 0x1ffc
    if sc == 0:
        if m == 0x1808 and v[0] or m == 0x1d94:
            n += 1; S = R.get(0x8c4, 0) ; h = (S >> 16) + (S & 0xffff); fmt = R.get(0x208, 0); pc = R.get(0x20c, 0); pz = R.get(0x22c, 0)
            clr = m == 0x1d94; msk = R.get(0x324, 0); st = R.get(0x220, 0)
            if (v[0] & 0xf0 if clr else msk) and st & 1: note('clear colour' if clr else 'draw colour', R.get(0x210, 0) , R.get(0x210, 0) + h * (pc & 0xffff), R.get(0x194, 0) != 0xfeed0000)
            if (v[0] & 3 if clr else R.get(0xa70, 0) and R.get(0xa74, 0)): note('clear depth' if clr else 'draw depth', R.get(0x214, 0), R.get(0x214, 0) + h * pz, R.get(0x198, 0) != 0xfeed0000)
        for i, x in enumerate(v): R[m if k & 0x10000 else m + 4 * i] = x
    else:
        for i, x in enumerate(v): D[(sc, m if k & 0x10000 else m + 4 * i)] = x
        T.setdefault(('unit %d method %x' % (sc, m), v[0] if m in (0x30c, 0x310, 0x184, 0x188, 0x18c, 0x190, 0x194, 0x198, 0x400, 0x304, 0x308, 0x40c, 0x408) else 0), [n, n, 0, 0])[2] += 1
print(rec, n, 'draws and clears')
for (k, a), (f, l, c, z) in T.items():
    if not k.startswith('unit'):
        hit = [q for q, (lo, hi) in KEEP.items() if a < hi and z > lo]; print('  %-13s %7x..%7x  first at %5d last at %5d  %5d times %s' % (k, a, z, f, l, c, hit or ''))
print('commands of other units:', {'%s %x' % (k, a): c for (k, a), (f, l, c, z) in T.items() if k.startswith('unit')})
