"""field.py off [off ...]: which functions use the frame data at offset off (hex) of the front end block (lis hi / ori lo or addic pairs)"""
import sys, bisect; sys.path.insert(0, '@BO3@/src'); A = [int(x, 16) for x in sys.argv[1:]]; sys.argv = ['x']
from elfppc import Elf
e = Elf('@BO3@/input/EBOOT.elf'); own = lambda a: e.starts[bisect.bisect_right(e.starts, a) - 1]
W = e.W; B = e.B
for D in A:
    hi, lo = D >> 16, D & 0xffff; R = []
    hs = [i for i, w in enumerate(W) if w >> 26 == 15 and not w >> 16 & 31 and w & 0xffff in (hi, (D + 0x8000) >> 16)]
    for i in hs:
        r = W[i] >> 21 & 31
        for j in range(i + 1, min(i + 60, len(W))):
            w = W[j]; op = w >> 26
            if op == 24 and (w >> 21 & 31) == r and w & 0xffff == lo and W[i] & 0xffff == hi: R.append((B + 4 * j, 'ori')); break
            if op in (12, 13, 14, 32, 34, 36, 38, 40, 44, 48, 52) and (w >> 16 & 31) == r and w & 0xffff == lo and W[i] & 0xffff == (D + 0x8000) >> 16: R.append((B + 4 * j, 'op%d' % op)); break
            if op == 15 and (w >> 21 & 31) == r: break
    S = {}
    for a, k in R: S.setdefault(own(a), []).append('%x' % a)
    print('%x:' % D, '  '.join('%x(%s)' % (f, ' '.join(v[:6])) for f, v in sorted(S.items())))
