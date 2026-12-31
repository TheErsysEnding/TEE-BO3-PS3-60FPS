"""shorts.py: which snapshots hold real short index lists in the lists of the lamps"""
import sys, os; from world import *; from t_list import walk
for sn in sys.argv[1:]:
    try: w = World(sn)
    except Exception as e: print(sn, 'no:', repr(e)[:150]); continue
    m = w.m
    for b in w.b:
        q = m.r32(b.pool, 8); print(sn, 'block %x picture %x pool %x head %s limit %x used %x' % (b.d, b.num, b.pool, ' '.join('%08x' % x for x in q[:5]), m.r32(0x1b7e508), b.used), 'lamps', m.r32(b.d + 0xf1130), end=' ')
        for h in b.heads:
            if not h: print('| no list', end=' '); continue
            try: L = walk(m, h); ix = [(x[3], m.r32(x[0] + 8)) for x in L if x[1] == 0x181c]; print('| %d index lists, %d in the command memory' % (len(ix), sum((t & 15) == 1 and b.pool <= 0x30000000 + a < b.pool + 0x402000 for a, t in ix)), end=' ')
            except BaseException as e: print('|', repr(e)[:40], end=' ')
        print()
    m.close()
