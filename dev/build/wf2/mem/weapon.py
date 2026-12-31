import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/shadow'); sys.path.insert(0, '@BO3@/build/wf2/mem')
from sm import *; from vcache import fifo
for rec in ('frame1', 'hf0'):
    m = M(rec); O = [d for d in draws(m, tuple(range(8, 47))) if not isinstance(d, tuple) and d.prim and d.R and d.idx]; print(rec)
    W = {}
    for d in O:
        if d.step == 14:
            I = indices(d); a = 0x30000000 + (d.G[0x181c] & 0x7fffffff) + 2 * d.R[0][0]; W[a] = d; print('  list %08x n %5d prim %d vertices %5d..%5d uniq %5d fifo24 %5d vp %x bits %x out %06x in %04x a0 %08x fmt %08x step rows %s crc %08x' % (a, len(I), d.prim, I.min(), I.max(), len(np.unique(I)), fifo(I, 24), d.vp, d.G.get(0x1ff8, 0), d.G[0x1ff4], d.G[0x1ff0], d.G[0x1680], d.G[0x1740], collections.Counter(e.step for e in O if 0x30000000 + (e.G[0x181c] & 0x7fffffff) + 2 * e.R[0][0] == a), __import__('zlib').crc32(m.arr(a, len(I), '>u2').tobytes())))
