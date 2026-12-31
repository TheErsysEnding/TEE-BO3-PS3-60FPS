"""callchain.py ELF ADDRESS [depth]: who calls a function, over several levels (direct calls, jumps, and words in the data that point to it or to its descriptor). Only reads"""
import sys, struct, numpy as np
E = open(sys.argv[1], 'rb').read(); ph = struct.unpack_from('>Q', E, 32)[0]; n = struct.unpack_from('>H', E, 56)[0]; S = []
for i in range(n):
    t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', E, ph + 56 * i)
    if t == 1 and fs: S.append((va, off, fs, fl))
W = [(va, np.frombuffer(E, '>u4', fs // 4, off).astype(np.int64), fl) for va, off, fs, fl in S]
C = [(va, w) for va, w, fl in W if fl & 1]
def at(a):
    for va, w, fl in W:
        if va <= a < va + 4 * len(w): return int(w[(a - va) // 4])
T = []
for va, w in C:
    i = np.nonzero((w >> 26) == 18)[0]; x = w[i]; d = x & 0x3fffffc; d = np.where(d & 0x2000000, d - 0x4000000, d); ok = (x & 2) == 0; T.append((va + 4 * i[ok], (va + 4 * i + d)[ok], (x & 1)[ok]))
SRC = np.concatenate([t[0] for t in T]); DST = np.concatenate([t[1] for t in T]); LK = np.concatenate([t[2] for t in T])
def start(a):
    """begin of the function: behind the last blr or jump away that is followed by this code"""
    b = a
    while True:
        x = at(b - 4)
        if x is None or x == 0x4e800020 or x == 0: return b
        b -= 4
def pointers(f):
    R = []
    for va, w, fl in W:
        for i in np.nonzero(w == f)[0]: R.append(va + 4 * int(i))
    return R
def show(f, d, seen):
    if d < 0 or f in seen: return
    seen.add(f); k = np.nonzero(DST == f)[0]; ind = '  ' * (D - d)
    P = [p for p in pointers(f)]; Q = [q for p in P for q in pointers(p)]
    print('%s%x: called at %s%s' % (ind, f, ' '.join('%x%s' % (SRC[i], '' if LK[i] else 'j') for i in k[:12]) or '-', '; pointer at ' + ' '.join('%x' % p for p in P[:4]) + (' <- ' + ' '.join('%x' % q for q in Q[:6]) if Q else '') if P else ''))
    for i in k[:12]: show(start(int(SRC[i])), d - 1, seen)
D = int(sys.argv[3]) if len(sys.argv) > 3 else 5; f = start(int(sys.argv[2], 16)); show(f, D, set())
