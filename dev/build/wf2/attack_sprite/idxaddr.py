"""idxaddr.py rec: draws of the effect step of a recorded picture: index address, triangles, picture, corner base"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct; sys.dont_write_bytecode = True; H = '@BO3@/build/wf2/attack_sprite/'; sys.path[:0] = [H, '@BO3@/build/wf2/mem', '@BO3@/build/wf2/fpload']; A = sys.argv[1:]; sys.argv = ['x', A[0]]
from sprite import draws; from snapmem import Snap
S = Snap('fire'); PT = 0x14f2780; ep, sz, en = [S.u32(PT + 24 * 10 + 4 * k) for k in range(3)]; NM = {}
for i in range(en):
    x = ep + sz * i
    try:
        a = S.u32(x + 4)
        for o in range(0, sz, 4):
            p = S.u32(x + o)
            if 0x30000000 <= p < 0x3a000000 and S.ok(p, 40):
                n = S.cs(p, 60)
                if len(n) > 4 and n.isprintable(): NM[a & 0x0fffffff] = n; break
    except Exception: pass
m, D = draws(A[0]); print(len(D), 'draws')
for d in D:
    G = d['G']; I = d['I']; t = G.get(0x1a00, 0) & 0x0fffffff; print('%4d tri  index %08x type %x  corners %08x  picture %-34s program %x' % (len(I) // 3, G.get(0x181c, 0), G.get(0x1820, 0), G.get(0x1680, 0), NM.get(t, '%x' % t)[-34:], G.get(0x8e4, 0)), {k: v for k, v in d.items() if k not in 'GIC' and isinstance(v, (int, str))})
