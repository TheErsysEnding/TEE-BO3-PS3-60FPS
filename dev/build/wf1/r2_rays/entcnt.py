"""entcnt.py: how many entities the movement walk (192c40 -> 192670) and the ray walk (192278 -> 191a78) of main look at, and where they fall out; cost of both"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own, tree
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); m.option('cleanstack', 1); own(m); m._st = None; m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = run(m, 'main'); p = m.profile(); T = p.addr; c = lambda a: int(T.get(a, (0,))[0])
    print(snap, 'walks 192fa0', c(0x192fa0), 'nodes+calls 192c40', c(0x192c40), 'entities', c(0x192d18), '192670', c(0x192670), 'type 4 no', c(0x192790), 'dobj asked', c(0x1927cc), 'with dobj', c(0x192878), '630e5c yes', c(0x1928a4), 'box tests', c(0x192928), 'box yes', c(0x192938), '| no dobj', c(0x1929d0), 'contents asked', c(0x192a00), 'box tests', c(0x192a9c), 'yes', c(0x192aac))
    print('   rays: walks', c(0x1925cc), 'calls 192278', c(0x192278), '191a78', c(0x191a78), '5a1e04 all', c(0x5a1e04))
    m.option('mode', 0); tree(m, p, 0x192fa0, 0.002, 5); tree(m, p, 0x1925cc, 0.004, 2); m.close()
