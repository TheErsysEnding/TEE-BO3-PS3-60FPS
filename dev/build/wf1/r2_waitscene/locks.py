import sys, collections, bisect; sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
E = Elf('@BO3@/input/EBOOT.elf'); fs = lambda a: E.starts[bisect.bisect_right(E.starts, a) - 1]
D = collections.defaultdict(list)
for c in E.calls[0x5ad828]:
    r4 = None; r5 = None
    for k in range(1, 40):
        w = E.W[(c - E.B) // 4 - k]
        if r4 is None and w >> 26 == 14 and w >> 21 & 31 == 4: r4 = (w & 0xffff) if not w >> 16 & 31 else 'r%d+%d' % (w >> 16 & 31, w & 0xffff)
        elif r4 is None and w >> 26 == 24 and w >> 16 & 31 == 4: r4 = 'r%d' % (w >> 21 & 31)
        if r5 is None and w >> 26 == 14 and w >> 21 & 31 == 5: r5 = (w & 0xffff) if not w >> 16 & 31 else 'x'
        elif r5 is None and w >> 26 == 24 and w >> 16 & 31 == 5: r5 = 'r%d' % (w >> 21 & 31)
        if r4 is not None and r5 is not None: break
    D[str(r4)].append((fs(c), c, r5))
for k in sorted(D): print(k, len(D[k]), ' '.join('%x(%s)' % (f, r) for f, c, r in D[k]))
