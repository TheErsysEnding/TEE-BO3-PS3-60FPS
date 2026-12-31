"""window.py rec steps: how many corners have to be loaded when a draw is cut into pieces of N indices and the transformed corners stay in a window of R corners:
 own = every piece loads its own range; slide = only the corners above the highest one so far (the window holds the last R corner numbers), a piece that needs a lower corner than the window holds is 'back' (loads its own range again)"""
import sys; from lib import *; import numba as nb
@nb.njit
def run(I, N, R, o):
    top = -1; low = 0
    for s in range(0, len(I), N):
        lo, hi = 1 << 30, -1
        for q in range(s, min(len(I), s + N)): lo = min(lo, I[q]); hi = max(hi, I[q])
        o[0] += 1; o[1] += hi - lo + 1
        if hi - lo + 1 > R: o[2] += 1; o[3] += min(len(I), s + N) - s; top = -1; continue
        if top < 0 or lo < low or lo > top + 1: o[5] += top >= 0; o[4] += hi - lo + 1; low = lo; top = hi
        elif hi > top: o[4] += hi - top; top = hi; low = max(low, top - R + 1); o[6] += lo < low
rec = sys.argv[1]; m = sm.M(rec); S = {}
for d in sm.draws(m, tuple(int(x) for x in sys.argv[2:])):
    if isinstance(d, tuple) or d.prim != 5: continue
    I = sm.indices(d)
    if I is None: continue
    I = I.astype(np.int64)
    for N in (384, 768, 1023, 1536):
        for R in (1024, 2048): run(I, N, R, S.setdefault((d.step, N, R), np.zeros(8, np.int64)))
for k in sorted(S): o = S[k]; print('step %d pieces of %4d window %4d: %5d pieces, own ranges %6d corners, sliding %6d corners, %3d starts again, %d lost low corners; %3d pieces too wide (%d indices)' % (*k, o[0], o[1], o[4], o[5], o[6], o[2], o[3]))
