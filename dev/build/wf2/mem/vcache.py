"""vcache.py record: how many corners the chip transforms per step with the present order of the triangles (post-transform cache modelled as queue or as least recently used, several sizes)
and with the triangles of every draw in a better order (tipsify, Sander 2007), same triangles, same corners"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/shadow'); sys.path.insert(0, '@BO3@/build/wf2/mem')
from sm import *
import numba as nb
@nb.njit(cache=True)
def fifo(I, n):
    q = np.full(n, -1, np.int64); k = 0; c = 0
    for v in I:
        h = False
        for j in range(n):
            if q[j] == v: h = True; break
        if not h: q[k] = v; k = (k + 1) % n; c += 1
    return c
@nb.njit(cache=True)
def lru(I, n):
    q = np.full(n, -1, np.int64); c = 0
    for v in I:
        p = -1
        for j in range(n):
            if q[j] == v: p = j; break
        if p < 0: c += 1; p = n - 1
        for j in range(p, 0, -1): q[j] = q[j - 1]
        q[0] = v
    return c
@nb.njit(cache=True)
def tipsify(I, nv, k):
    """I = triangles x 3 with numbers 0..nv-1; returns the new order of the triangle numbers"""
    nt = len(I) // 3; cnt = np.zeros(nv + 1, np.int64)
    for v in I: cnt[v + 1] += 1
    off = np.cumsum(cnt); adj = np.zeros(len(I), np.int64); pos = off[:-1].copy(); live = np.zeros(nv, np.int64)
    for t in range(nt):
        for j in range(3): v = I[3 * t + j]; adj[pos[v]] = t; pos[v] += 1; live[v] += 1
    ct = np.zeros(nv, np.int64); dead = np.zeros(len(I) + 1, np.int64); nd = 0; em = np.zeros(nt, np.bool_); O = np.zeros(nt, np.int64); no = 0; f = 0; s = k + 1; i = 0; cand = np.zeros(len(I), np.int64)
    while f >= 0:
        nc = 0
        for a in range(off[f], off[f + 1]):
            t = adj[a]
            if not em[t]:
                for j in range(3):
                    v = I[3 * t + j]; dead[nd] = v; nd += 1; cand[nc] = v; nc += 1; live[v] -= 1
                    if s - ct[v] > k: ct[v] = s; s += 1
                O[no] = t; no += 1; em[t] = True
        n = -1; m = -1
        for a in range(nc):
            v = cand[a]
            if live[v] > 0:
                p = 0
                if s - ct[v] + 2 * live[v] <= k: p = s - ct[v]
                if p > m: m = p; n = v
        if n == -1:
            while nd > 0:
                nd -= 1; d = dead[nd]
                if live[d] > 0: n = d; break
            while n == -1 and i < nv:
                if live[i] > 0: n = i
                i += 1
        f = n
    return O
@nb.njit(cache=True)
def greedy(I, nv, k):
    """Forsyth's way: always the triangle with the best score of its corners; queue of k"""
    nt = len(I) // 3; cnt = np.zeros(nv + 1, np.int64)
    for v in I: cnt[v + 1] += 1
    off = np.cumsum(cnt); adj = np.zeros(len(I), np.int64); pos = off[:-1].copy(); live = np.zeros(nv, np.int64)
    for t in range(nt):
        for j in range(3): v = I[3 * t + j]; adj[pos[v]] = t; pos[v] += 1; live[v] += 1
    em = np.zeros(nt, np.bool_); O = np.zeros(nt, np.int64); q = np.full(k + 3, -1, np.int64); where = np.full(nv, -1, np.int64); nq = 0; scan = 0
    for no in range(nt):
        best = -1.0; bt = -1
        for a in range(min(nq, k)):
            v = q[a]
            for b in range(off[v], off[v + 1]):
                t = adj[b]
                if em[t]: continue
                sc = 0.0
                for j in range(3):
                    w = I[3 * t + j]; p = where[w]
                    if p >= 0 and p < k: sc += 0.75 if p < 3 else (1.0 - (p - 3) / (k - 3)) ** 1.5
                    sc += 2.0 / np.sqrt(live[w])
                if sc > best: best = sc; bt = t
        if bt < 0:
            while em[scan]: scan += 1
            bt = scan
        em[bt] = True; O[no] = bt
        for j in range(3):
            v = I[3 * bt + j]; live[v] -= 1; p = where[v]
            if p < 0: p = min(nq, k + 2); nq = min(nq + 1, k + 3); 
            if q[p] >= 0 and q[p] != v: where[q[p]] = -1
            for a in range(p, 0, -1):
                q[a] = q[a - 1]
                if q[a] >= 0: where[q[a]] = a
            q[0] = v; where[v] = 0
    return O
if __name__ == '__main__':
    rec = sys.argv[1]; m = M(rec); ST = (8, 9, 12, 14, 15, 16, 17, 18); O = draws(m, ST); SI = (12, 16, 20, 24, 32, 45); T = collections.defaultdict(collections.Counter); MEMO = {}; KEYS = collections.defaultdict(collections.Counter)
    for d in O:
        if isinstance(d, tuple) or d.prim != 5 or not d.R or not d.idx: continue
        key = (d.G[0x181c], tuple(d.R))
        if key not in MEMO:
            I = indices(d); u, J = np.unique(I, return_inverse=True); J = J.astype(np.int64); r = {'idx': len(I), 'uniq': len(u)}
            for n in SI: r['fifo%d' % n] = fifo(J, n); r['lru%d' % n] = lru(J, n)
            for n in (16, 24, 32):
                for nm, fn in (('tip', tipsify), ('gre', greedy)):
                    o = fn(J, len(u), n); assert len(np.unique(o)) == len(J) // 3; K = J.reshape(-1, 3)[o].reshape(-1); r['%s%d' % (nm, n)] = min(fifo(K, n), r['fifo%d' % n])
                r['best%d' % n] = min(r['tip%d' % n], r['gre%d' % n])
            MEMO[key] = r
        KEYS[d.step][key] += 1
        for a, b in MEMO[key].items(): T[d.step][a] += b
        T[d.step]['draws'] += 1
    for s in ST:
        t = T[s]
        if not t['idx']: continue
        n = t['idx'] / 3; print('== step %d %s: %d draws, %d different lists, %d triangles, unique corners per triangle %.3f' % (s, NAMES[s], t['draws'], len(KEYS[s]), n, t['uniq'] / n))
        print('    now    ' + '  '.join('fifo%d %.3f' % (k, t['fifo%d' % k] / n) for k in SI) + ' | ' + '  '.join('lru%d %.3f' % (k, t['lru%d' % k] / n) for k in SI))
        print('    better ' + '  '.join('%d: tipsify %.3f greedy %.3f best %.3f = %+.1f %%' % (k, t['tip%d' % k] / n, t['gre%d' % k] / n, t['best%d' % k] / n, 100 * (t['best%d' % k] / t['fifo%d' % k] - 1)) for k in (16, 24, 32)))
