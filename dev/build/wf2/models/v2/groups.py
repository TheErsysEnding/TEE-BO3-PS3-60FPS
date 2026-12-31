"""groups.py: loaded corners when neighbouring pieces of an index list are joined as long as their common range fits into the work memory of N corners"""
from lib import *
from chunks0 import idx
for rec in ('frame2', 'frame3'):
    m, L = load(rec, (12, 16, 19))
    for st in (12, 16, 19):
        I = [idx(d)[0].astype(np.int32) for d in L if d.step == st]
        for ch in (192, 384):
            P = []
            for i in I: P.append([(int(j.min()), int(j.max()), len(j)) for j in (i[k:k + ch] for k in range(0, len(i), ch))])
            o = []
            for N in (1024, 1280, 1536, 2048, 2560, 3072, 4096):
                tot = grp = bad = badn = 0
                for p in P:
                    lo = hi = None
                    for a, b, n in p:
                        if b - a + 1 > N: bad += 1; badn += n; continue
                        if lo is None: lo, hi = a, b
                        elif max(hi, b) - min(lo, a) + 1 > N: tot += hi - lo + 1; grp += 1; lo, hi = a, b
                        else: lo, hi = min(lo, a), max(hi, b)
                    if lo is not None: tot += hi - lo + 1; grp += 1
                o.append('%d: %d corners, %d groups, %d too wide (%d indices)' % (N, tot, grp, bad, badn))
            print(rec, st, 'piece', ch, '\n    ' + '\n    '.join(o))
