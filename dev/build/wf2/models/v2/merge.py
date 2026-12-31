"""merge.py rec: how many corners would the chip still calculate after my lists when (a) corners with the same raw position are one corner, (b) the triangles are put into a better order. FIFO of 24"""
from lists import *; import numba as nb
rec = sys.argv[1]; patch = 'spu/%s.patch' % rec
@nb.njit(cache=True)
def fifo(I, n):
    last = np.full(65536, -100000, np.int64); c = 0
    for v in I:
        if c - last[v] >= n or last[v] < 0: last[v] = c; c += 1
    return c
@nb.njit(cache=True)
def greedy(T, nv, n):
    """order by a simple greedy rule: next = triangle with most corners in the store (FIFO n), first one in the old order as start (all triangles tried: only a bound)"""
    m = len(T); done = np.zeros(m, np.bool_); last = np.full(nv, -100000, np.int64); c = 0; out = np.zeros(m, np.int64)
    for k in range(m):
        best = -1; bs = -1.0
        for t in range(m):
            if done[t]: continue
            s = 0.0
            for j in range(3):
                a = c - last[T[t, j]]
                if last[T[t, j]] >= 0 and a < n: s += 1.0 + a / 1000.
            if s > bs: bs = s; best = t
            if s > 3: break
        done[best] = True; out[k] = best
        for j in range(3):
            v = T[best, j]
            if last[v] < 0 or c - last[v] >= n: last[v] = c; c += 1
    return c
def readpatch(f):
    B = open(f, 'rb').read(); o = 0; P = {}; pool = None
    while o < len(B):
        k, a, n = struct.unpack_from('>3I', B, o); o += 12; d = B[o:o + n]; o += n
        if k == 0: pool = (a, d)
        else: P[a] = d
    return pool, P
pool, P = readpatch(patch); m, O = rd.load(rec); L = [d for d in O if isinstance(d, rd.D) and d.step in (11, 12, 16, 17, 18, 19)]
al = {d.addr: d for d in sm.draws(sm.M(rec), (11, 12, 16, 17, 18, 19)) if not isinstance(d, tuple) and d.prim == 5}; T = collections.defaultdict(collections.Counter)
new = {}
for a, b in P.items():
    w = struct.unpack('>%dI' % (len(b) // 4), b); new[a + 20] = w
for ad, d in al.items():
    q = sm.indices(d)
    if q is None or d.step not in (11, 12, 16, 17, 18, 19): continue
    c = T[d.step]; c['draws'] += 1; q = q.astype(np.int64); c['old'] += fifo(q, 24)
    if ad in new:
        w = new[ad]
        if not any(w): c['empty'] += 1; continue
        n = 0
        for x in w[8:8 + (w[7] >> 18 & 0x7ff)]: n += (x >> 24) + 1
        z = w[3] + 0x30000000 - pool[0]; q = np.frombuffer(pool[1], '>u2', n, z).astype(np.int64)
    u, inv = np.unique(q, return_inverse=True); raw = sm.attr(d, 0, u)[:, :3]; up, ip = np.unique(raw, axis=0, return_inverse=True); ip = ip.reshape(-1)
    c['tri'] += len(q) // 3; c['fifo24'] += fifo(q, 24); c['fifo63'] += fifo(q, 63); c['unique'] += len(u); c['uniquepos'] += len(up); mq = ip[inv]; c['merged24'] += fifo(mq, 24); c['merged63'] += fifo(mq, 63)
    if len(q) < 6000: c['greedy24'] += greedy(inv.reshape(-1, 3).astype(np.int64), len(u), 24); c['mgreedy24'] += greedy(mq.reshape(-1, 3), len(up), 24)
for s in sorted(T): print(s, dict(T[s]))
