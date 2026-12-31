"""target.py rec : which picture memories are written per step, and which draws read each of them as a texture (chip offsets)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
import numpy as np
from tex import *
rec = sys.argv[1]; m = Mem(rec); z, R = load(rec); W = collections.OrderedDict(); fpc = {}; Rd = collections.OrderedDict()
for i in range(len(z['step'])):
    r = np.array(R[i]); s = int(z['step'][i]); k = int(z['kind'][i]); col = (int(r[0x210 >> 2]), int(r[0x194 >> 2]) & 0xffff); dep = (int(r[0x214 >> 2]), int(r[0x198 >> 2]) & 0xffff); tgt = int(r[0x220 >> 2]); clip = (int(r[0x200 >> 2]) >> 16, int(r[0x204 >> 2]) >> 16)
    key = (s, 'c %x' % col[0] if tgt else 'c -', 'z %x' % dep[0], clip, 'fmt %08x pitch %x z %x' % (r[0x208 >> 2], r[0x20c >> 2], r[0x22c >> 2])); t = W.setdefault(key, [0, 0, i]); t[1 if k == 9 else 0] += 1
    if k == 9: continue
    p = int(r[0x8e4 >> 2]); 
    if p not in fpc: fpc[p] = fpunits(m, p)
    for u, n in (fpc[p][0] or {}).items():
        d = desc(r, u)
        if d['loc'] == 0 or 1:
            q = (d['off'], d['loc'], d['fmt'], d['w'], d['h'], bool(d['lin'])); Rd.setdefault(q, collections.Counter())[s] += 1
print('== written'); 
for k, v in W.items(): print('%2d %-22s %-12s %-12s %-12s %s  draws %d clears %d' % (k[0], NAMES[k[0]] if k[0] < len(NAMES) else '-', k[1], k[2], '%dx%d' % k[3], k[4], v[0], v[1]))
T = set(int(k[1][2:], 16) for k in W if k[1] != 'c -') | set(int(k[2][2:], 16) for k in W)
print('== read as a texture'); 
for q, c in Rd.items():
    if q[0] in T or q[5]: print('off %08x loc %s %s %dx%d %s' % (q[0], q[1], q[2], q[3], q[4], 'linear' if q[5] else ''), {('%d' % s): n for s, n in c.items()})
