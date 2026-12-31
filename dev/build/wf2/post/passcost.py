"""passcost.py [recording] [steps,..]: cost model (cyc.py) for every pixel program that my steps use (post-processing 45, depth copy 23, HUD 2, end 46): program address, draws, model cycles, passes; pixels only for full-screen passes (from the scissor)"""
import sys; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; A = sys.argv[1:]; sys.argv = ['x']
from pm import *; import cyc, ir; from fx import words, text
m = M(A[0] if A else 'frame2', None); W = [int(x) for x in A[1].split(',')] if len(A) > 1 else [2, 23, 45, 46]; D = {}
for a, st, kind, G, x in full(m):
    if kind != 'DRAW' or not st or st[-1] not in W: continue
    p = G[0x8e4]; k = (st[-1], p, G.get(0x2b8 // 1, 0) if 0 else G.get(0x208, 0)); sc = (G.get(0x8c0, 0) >> 16, G.get(0x8c4, 0) >> 16); D.setdefault(k, [0, sc, G.get(0x310, 0), G.get(0x1d60, 0)])[0] += 1
for (s, p, su), (n, sc, bl, rg) in D.items():
    b = m.rd((0xc0000000 if p & 3 == 1 else 0x30000000) + (p & ~3), 8192); o = words(b)[1]; b = b[:o]
    try: r = cyc.report(b, (1,) if s == 45 and o == 448 else ()); c = r.split('\n')[0]
    except Exception as e: c = 'model: %s' % e; r = ''
    print('step %d prog %x surface %x draws %d scissor %s blend %x regs %d: %s' % (s, p & ~3, su, n, sc, bl, rg >> 24, c))
    if len(A) > 2: print('\n'.join('      ' + x for x in text(b)) + '\n' + r)
