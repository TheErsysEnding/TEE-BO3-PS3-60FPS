"""chunks.py: how wide are the corner numbers inside pieces of the index lists (needed for the size of the work memory)"""
from lib import *
import collections
def idx(d):
    G = d.G; a = G.get(0x181c, 0); t = G.get(0x1820, 0); n = sum(c for f, c in d.R); f0 = d.R[0][0]
    ea = (a + 0x30000000 if t & 1 else a + 0xc0000000) + 2 * f0
    return d.m.arr(ea, n, '>u2'), t
for rec in ('frame2', 'frame3'):
    m, L = load(rec, (12, 16, 19, 17, 18))
    for st in (12, 16, 19, 17, 18):
        Q = [d for d in L if d.step == st]; I = []; vid = 0
        for d in Q:
            i, t = idx(d)
            if i is None: print('missing', d.no); continue
            if not t & 1: vid += 1
            I.append(i.astype(np.int32))
        n = np.array([len(i) for i in I]); print(rec, st, 'draws', len(I), 'indices', n.sum(), 'draws <=36:', (n <= 36).sum(), '<=384', (n <= 384).sum(), '>1536', (n > 1536).sum(), '>12288', (n > 12288).sum(), 'video', vid, 'not divisible by 3', (n % 3 != 0).sum())
        whole = sum(int(i.max() - i.min() + 1) for i in I); print('   corners if whole draws are loaded', whole, 'biggest range', max(int(i.max() - i.min() + 1) for i in I), 'draws with range > 4 x corners', sum((i.max() - i.min() + 1) > 4 * len(np.unique(i)) for i in I), 'unique', sum(len(np.unique(i)) for i in I))
        for ch in (1536, 768, 384):
            r = []; 
            for i in I:
                for k in range(0, len(i), ch): j = i[k:k + ch]; r.append((len(j), int(j.max() - j.min() + 1)))
            r = np.array(r); w = r[:, 1]; print('   pieces of %4d: %5d pieces, corners loaded %7d, > 1024: %d, > 1280: %d (indices %d), > 1536: %d, > 2048: %d (indices %d) max %d' % (ch, len(r), w.sum(), (w > 1024).sum(), (w > 1280).sum(), r[w > 1280, 0].sum(), (w > 1536).sum(), (w > 2048).sum(), r[w > 2048, 0].sum(), w.max()))
