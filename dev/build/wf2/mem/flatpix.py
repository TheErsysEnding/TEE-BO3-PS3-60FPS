"""flatpix.py [draws.txt] [record]: pixels (from the simulator) whose program reads textures of one single colour, per step and per program"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
import numpy as np
from tex import *; from flat import content
F = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/wf2/sim/stat_draws.txt'
L = [l.split() for l in open(F)]; H = L[0]; ix = {n: i for i, n in enumerate(H)}; S = {}
for r in L[1:]: S[int(r[ix['step']]), int(r[ix['addr']], 16)] = (4 * int(r[ix['shadedq']]), int(r[ix['visible']]), int(r[ix['fpinst']]), r[ix['fp']])
REC = sys.argv[2] if len(sys.argv) > 2 else 'frame1'; m = Mem(REC); z, R = load(REC); C = {}; T = collections.defaultdict(collections.Counter); PP = collections.Counter(); miss = collections.Counter(); fpc = {}
for i in np.nonzero(z['kind'] != 9)[0]:
    s = int(z['step'][i]); k = (s, int(z['addr'][i]))
    if k not in S: miss[s] += 1; continue
    px = S[k][0]; t = T[s]; t['px'] += px; t['inst'] += px * S[k][2]
    r = np.array(R[i]); p = int(r[0x8e4 >> 2])
    if p not in fpc: fpc[p] = fpunits(m, p)
    us = fpc[p][0]
    if not us or not px: continue
    fl = []
    for u, n in us.items():
        d = desc(r, u); key = (d['off'], d['loc'], d['fmt'], d['w'], d['h'], d['mip'])
        if key not in C: C[key] = content(m, d)
        c = C[key]
        if c is not None and (c[0] == c[1]).all(): fl.append((u, tuple(int(x) for x in c[0]), n))
    t['tex px'] += px * sum(us.values()); t['flat tex px'] += px * sum(n for _, _, n in fl)
    if fl: t['px with flat'] += px; t['inst with flat'] += px * S[k][2]; PP[s, S[k][3], S[k][2], tuple(fl)] += px
print('not joined', dict(miss))
for s in sorted(T):
    t = T[s]
    if t['px']: print('step %2d %-22s shaded %8d px, %6.1f M instr | with flat textures %5.1f %% of the pixels, %5.1f %% of the instructions | texture reads %.2f per px, flat %.2f (%.1f %%)' % (s, NAMES[s], t['px'], t['inst'] / 1e6, 100 * t['px with flat'] / t['px'], 100 * t['inst with flat'] / max(1, t['inst']), t['tex px'] / t['px'], t['flat tex px'] / t['px'], 100 * t['flat tex px'] / max(1, t['tex px'])))
for (s, fp, n, fl), px in PP.most_common(30): print('  step %2d fp %s %3d instr %7d px  %s' % (s, fp, n, px, '  '.join('unit %d = %d %d %d %d x%d' % ((u,) + c + (k,)) for u, c, k in fl)))
