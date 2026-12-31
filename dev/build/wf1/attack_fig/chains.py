"""chains.py: every way in which a whole picture (main) and a whole server frame reach the ray-against-figure functions, and the functions that make or clear objects"""
import sys; sys.argv = ['x']
from base import *
import collections
for snap in ('fire', 'r20c'):
    for who in ('main', 'server'):
        m = rig(snap, who); C = collections.Counter(); 
        def h(tag):
            def f(m):
                sp = m.regs.r[1] & M32; c = [m.regs.lr & M32]
                for _ in range(14):
                    sp = struct.unpack('>Q', m.read(sp, 8))[0] & M32
                    if not sp or sp < 0xd0000000: break
                    try: c.append(struct.unpack('>Q', m.read(sp + 16, 8))[0] & M32)
                    except Exception: break
                C[tag + ' ' + ' < '.join('%x' % x for x in c)] += 1; return 'original'
            return f
        for a in (0x191a78, 0x5ef8c0): m.hook(a, py=h('%x' % a), args=0, log=False)
        r = run(m, who); print('==', snap, who, r.stop, r.n)
        for k, v in C.most_common(30): print('  %5d %s' % (v, k[:330]))
        m.close()
