"""holes.py: counterexamples for the version of the author (01:51)"""
from lab import *
P0 = 0x1001
for sn in ('r20',):
    t = T(sn); m = t.m
    print(sn, 'data %x view %x picture %x' % (t.d, t.v, t.pic)); 
    for i, a in enumerate(t.starts): print('   head of list %d at %x:' % (25 + i, a), ' '.join('%08x' % x for x in m.r32(a, 8)), 'record', ' '.join('%08x' % x for x in m.r32(t.recs + 48 * (25 + i), 12)))
    # 1: the list of the last picture is gone (another picture uses the memory), check() reads what stands there now
    t.fresh(); a = t.go(P0); [m.w32(x + 12, P0 + 2) for x in t.starts]; b = t.go(P0 + 1, heads=False); say(b == (0, 1, 2, 3), 'the memory of the last picture is in use for the picture after next (number in the head): a list may not be accepted by it; drawn', a, b)
    # 2: pool of commands full: the list has no beginning, the game jumps nowhere, the map is not drawn
    t.fresh(); t.go(P0); t.go(P0 + 1); K, k = t.keys(3); ent = [x for x in k if x[0] >> 20 & 15 == 5][0]; e = t.d + 4 * (ent[1] & 0xffff)
    m.w32(e + 52, m.r32(e + 52) + 0x100); r = t.recs + 48 * 28; old = m.r32(r, 12); m.w32(r, 0, 0, 0, old[3], old[4], 0)
    c = t.go(P0 + 2); m.w32(r, *old); d = t.go(P0 + 3); e2 = t.go(P0 + 4); say(3 in d, 'thing in the light of lamp 3 moved, in this picture the command memory was full (no list): next picture must draw map 3; drawn', c, d, e2)
    m.close()
import lab; print('ALL RIGHT' if not lab.bad else 'WRONG: %d' % lab.bad)
