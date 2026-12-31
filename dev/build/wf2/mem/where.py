"""where.py rec steps: main memory areas of the vertex attributes and indices of these steps: distinct 4 KB pages, spans, by stream kind"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from vfmt import attrs
from frame import *
def used(m, z, R, steps, kinds=('main',)):
    """list of (step, row, stream key, start, bytes, stride, type list, first..last vertex)"""
    O = []
    for i in np.nonzero(np.isin(z['step'], steps))[0]:
        if z['kind'][i] == 9: continue
        r = R[i]; A = [a for a in attrs(r) if int(r[0x1ff0 >> 2]) >> a[0] & 1]; ia = int(r[0x181c >> 2]); f = int(r[0x1820 >> 2]); n = int(z['idx'][i])
        P = z['parts'][i] if 'parts' in z else None; rng = None
        O.append((int(z['step'][i]), int(i), A, ia, f, n))
    return O
def indices(m, z, R, i, parts):
    r = R[i]; ia = int(r[0x181c >> 2]); f = int(r[0x1820 >> 2]); b = (0x30000000 if f & 1 else 0xc0000000) + ia; o = []
    for v in parts: c, s = (v >> 24) + 1, v & 0xffffff; q = m.b(b + 2 * s, 2 * c); o.append(np.frombuffer(q, '>u2'))
    return np.concatenate(o) if o else np.zeros(0, '>u2')
