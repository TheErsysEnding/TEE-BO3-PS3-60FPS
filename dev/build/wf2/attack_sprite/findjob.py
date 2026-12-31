"""findjob.py SNAP desc: places in main memory that hold the address of a job description, with the words around (parameters of its starts)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap(sys.argv[1]); D = int(sys.argv[2], 16); n = 0
for a, l, m, o in S.R:
    if a >= 0xc0000000: continue
    for s in range(0, l & ~3, 1 << 24):
        w = m[o + s:o + min(l & ~3, s + (1 << 24))]; w = w[:len(w) // 4 * 4].view('>u4') if (o + s) % 4 == 0 else np.frombuffer(bytes(w), '>u4')
        for i in np.nonzero(w == D)[0]:
            x = a + s + 4 * int(i); q = S.words(x - 28, 40) if S.ok(x - 28, 160) else []; n += 1
            print('%x:' % x, ' '.join('%x' % v for v in q))
print(n)
