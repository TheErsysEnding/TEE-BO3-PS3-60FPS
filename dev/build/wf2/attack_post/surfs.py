"""surfs.py snap: finds the world surface records (96 bytes) and the longest run that the changed SPE program could join"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
import numpy as np
S = Snap(sys.argv[1] if len(sys.argv) > 1 else 'r20'); A = 0x34e3a670
def rec(a):
    w = S.words(a, 24); return w
def good(a):
    try: w = rec(a)
    except Exception: return False
    tri = w[14] & 0xffff; vc = w[14] >> 16
    return 0 < tri < 65536 and 0 < vc and w[15] < 0x4000000 and w[15] % 3 == 0 and w[7] < 0x10000000
lo = A
while good(lo - 96): lo -= 96
hi = A
while good(hi): hi += 96
n = (hi - lo) // 96; print('records %x..%x: %d' % (lo, hi, n))
for a in (lo - 96, lo, lo + 96, A, hi - 96, hi): print('%x' % a, ' '.join('%08x' % x for x in rec(a)))
R = [(int(w[7]), int(w[15]), int(w[14] & 0xffff), int(w[14] >> 16), int(w[16]), int(w[23])) for w in (rec(lo + 96 * i) for i in range(n))]
print('triangles', sum(r[2] for r in R), 'bases', len(set(r[0] for r in R)), 'largest single surface', max(r[2] for r in R))
F = {}
for i, r in enumerate(R): F.setdefault((r[0], r[1]), []).append(i)
print('records with the same base and first index:', sum(len(v) > 1 for v in F.values()))
best = {}
def run(i):
    t = 0; k = 0; j = i
    while True:
        t += R[j][2]; k += 1; q = F.get((R[j][0], R[j][1] + 3 * R[j][2]))
        if not q: return t, k
        j = q[0]
T = sorted(((run(i), i) for i in range(n)), reverse=True)[:5]; print('longest runs (triangles, surfaces), first surface:', T)
b = {}
for r in R: b[r[0]] = b.get(r[0], 0) + r[2]
print('triangles per base, largest:', sorted(b.values(), reverse=True)[:5], '| limit of the 4080 byte buffer: 84736 triangles')
