"""hitrun.py snap: one picture with all figure jobs through the lines, every read place with its address -> hit_<snap>.npy (job, place, address, bytes)"""
import sys, shutil, numpy as np; from cachetest import *
for s in sys.argv[1:]:
    m, M, w, l, t = one(s, 1, 0, 2); J, a = table(l); print(s, w[:100], '%.0f s' % t, 'jobs', len(J), 'stale', [sum(j[7 + i] for j in J) for i in range(6)]); d = np.fromfile(H + 'hit.bin', '<u4').reshape(-1, 4); o = []; e = np.nonzero(d[:, 0] == 0xffffffff)[0]; b = 0
    for x in e: q = d[b:x]; o.append(np.column_stack([np.full(len(q), d[x, 1]), q[:, :3]])); b = x + 1
    o = np.concatenate(o); np.save(H + 'hit_%s.npy' % s, o); print(len(o), 'reads,', len(set(o[:, 1].tolist())), 'places'); m.close()
