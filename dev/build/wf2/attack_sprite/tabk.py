"""tabk.py: the shortener's table 'worth it' in the snapshot: entry of every effect template (pool 7), number of entries"""
import sys, struct, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn in sys.argv[1:]:
    S = Snap(sn); u = S.u32; T = S.rd(0x2c96100, 512); print(sn, 'table', collections.Counter(T))
    PT = 0x14f2780; ep, sz, en, a, b, q = [u(PT + 24 * 7 + 4 * k) for k in range(6)]; C = collections.Counter(); H = collections.defaultdict(list)
    for i in range(en):
        x = ep + sz * i
        if not S.ok(x, 16): continue
        n = u(x)
        if not S.ok(n, 28): continue
        nm = S.cs(n, 60); key = u(x + 4)
        if not 0x10000 <= key < 0x40000000: continue
        h = (key >> 7 ^ key >> 17) & 511; H[h].append(nm)
        if nm.startswith('effect_simple.hlsl#'): print('  %s template %x length %x index %d: %d' % (nm[:27], key, u(x + 8), h, T[h]))
    print('  templates', sum(map(len, H.values())), 'indices used', len(H), 'largest group', max(map(len, H.values())))
