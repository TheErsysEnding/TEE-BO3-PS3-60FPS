"""Orders the operations of superops.py so that a result is not read by the instruction right behind the one that makes it (the vertex unit has to wait then).
Model of a program's time as measured on the chip (model.py): every instruction one cycle; the result of an instruction can be read by the next but one, of MUL MOV MAX SLT SSG without a scalar half already by the next one;
the condition code 4 later. sched2.py [seconds] [name] [form ...] [write]  : searches (numba, simulated annealing over priorities), prints instructions / cycles per program; with 'write' the orders go to sched_<variant>_<form><name>.pkl"""
import sys, math, pickle, time; sys.path.insert(0, '@BO3@/build/wf2/attack_vp/src_vp')
import numpy as np, numba as nb; from sched import *; import sched as S1
FL = {'safe': SAFE, 'dual': F(dual=1), 'full': FULL, 'exact': F(dual=1)}      # exact = dual with the figure position calculated as the game does it
from model import FAST
def data(p):
    L = p.L; n = len(L); kind = np.zeros((n, n), np.int8); av0 = np.full(n, -99.0, np.float32)
    for a in range(n):
        x = L[a]
        for b in p.deps[a]:
            y = L[b]; k = 1                                             # 1 = only the order, 2 = reads the result, 3 = condition code
            if y.dv and any(nm == y.dv and c & y.dm for _, nm, c in x.sv): k = 2
            if x.dv and x.dv == y.dv and x.tie: k = 2
            if x.tie and y.cc: k = 3
            kind[a, b] = k
        for _, nm, c in x.sv:
            if nm in p.fixed: av0[a] = max(av0[a], -3 + p.fixed[nm] + 2)      # the rows of the bones come out of the three MADs in front
    fast = np.array([bool(o.ins.vo) and o.ins.vo in FAST for o in L]); isv = np.array([bool(o.ins.vo) for o in L]); pr = np.array(p.pairs); use = np.zeros((len(p.use), n), bool)
    for i, u in enumerate(p.use): use[i, list(u)] = True
    return kind, av0, fast, isv, pr, use, np.array(p.w, np.float64)
@nb.njit(cache=True)
def listrun(prio, kind, av0, fast, isv, pr, PEN, PB, sv, ss):
    n = len(prio); left = np.zeros(n, np.int32)
    for a in range(n):
        for b in range(n):
            if kind[a, b]: left[a] += 1
    av = av0.copy(); done = np.zeros(n, nb.boolean); m = 0; cur = -1.0; rest = n
    while rest:
        best = -1e18; bv = -1; bs = -1
        for a in range(n):
            if done[a] or left[a]: continue
            w = max(0.0, av[a] - (cur + 1)); q = prio[a] - PEN * w
            if q > best: best = q; bv = a if isv[a] else -1; bs = -1 if isv[a] else a
        for a in range(n):
            if done[a] or left[a] or not isv[a]: continue
            for b in range(n):
                if done[b] or left[b] or isv[b] or not pr[a, b]: continue
                w = max(0.0, max(av[a], av[b]) - (cur + 1)); q = prio[a] + prio[b] + PB - PEN * w
                if q > best: best = q; bv = a; bs = b
        cur = max(cur + 1, av[bv] if bv >= 0 else -99, av[bs] if bs >= 0 else -99); sv[m] = bv; ss[m] = bs; m += 1
        for a in (bv, bs):
            if a < 0: continue
            done[a] = True; rest -= 1; L = 1.0 if (fast[a] and bs < 0) else 2.0
            for b in range(n):
                k = kind[b, a]
                if k: left[b] -= 1; av[b] = max(av[b], cur + (1.0 if k == 1 else L if k == 2 else 4.0))
    return m
@nb.njit(cache=True)
def cost(m, sv, ss, kind, av0, fast, use, w, per):
    n = kind.shape[0]; c = 0.0; t = np.zeros(n, np.float32)
    for p in range(use.shape[0]):
        cur = -1.0; k = 0
        for i in range(m):
            v, s = sv[i], ss[i]; uv = v >= 0 and use[p, v]; us = s >= 0 and use[p, s]
            if not uv and not us: continue
            k += 1; a0 = cur + 1
            for q in ((v if uv else -1), (s if us else -1)):
                if q < 0: continue
                a0 = max(a0, av0[q])
                for b in range(n):
                    kk = kind[q, b]
                    if kk and use[p, b]: a0 = max(a0, t[b] if kk == 2 else t[b] - 1 if kk == 1 else t[b] + 2)
            cur = a0
            if uv: t[v] = cur + (1.0 if fast[v] and not us else 2.0)
            if us: t[s] = cur + 2.0
        per[p, 0] = k; per[p, 1] = cur + 1; c += w[p] * (cur + 1)
    return c
@nb.njit(cache=True)
def anneal(N, seed, kind, av0, fast, isv, pr, use, w, prio0, T0, T1, PEN, PB, per, bestv, bests):
    np.random.seed(seed); n = len(prio0); cur = prio0.copy(); sv = np.zeros(n, np.int64); ss = np.zeros(n, np.int64); m = listrun(cur, kind, av0, fast, isv, pr, PEN, PB, sv, ss); cc = cost(m, sv, ss, kind, av0, fast, use, w, per); best = cc; bestm = m; bestv[:] = sv; bests[:] = ss
    for it in range(N):
        T = T0 * (T1 / T0) ** (it / N); q = cur.copy()
        for _ in range(np.random.randint(1, 5)): q[np.random.randint(0, n)] += np.random.normal() * 8
        m = listrun(q, kind, av0, fast, isv, pr, PEN, PB, sv, ss); c = cost(m, sv, ss, kind, av0, fast, use, w, per)
        if c <= cc or np.random.random() < math.exp(-(c - cc) / T):
            cur = q; cc = c
            if c < best: best = c; bestm = m; bestv[:] = sv; bests[:] = ss
    return best, bestm
def crit(kind, fast):
    n = kind.shape[0]; c = np.zeros(n)
    for a in range(n - 1, -1, -1):
        c[a] += 1
        for b in range(n):
            if kind[a, b]: c[b] = max(c[b], c[a] + (1 if kind[a, b] == 1 or fast[b] else 2))
    return c
def seqarr(seq): return np.array([a if a is not None else -1 for a, b in seq]), np.array([b if b is not None else -1 for a, b in seq])
def evaluate(p, seq): D = data(p); per = np.zeros((len(p.w), 2)); v, s = seqarr(seq); c = cost(len(seq), v, s, D[0], D[1], D[2], D[5], D[6], per); return c / D[6].sum(), per
def search(p, secs, seed=1, verbose=0):
    kind, av0, fast, isv, pr, use, w = data(p); n = len(p.L); per = np.zeros((len(w), 2)); bv = np.zeros(n, np.int64); bs = np.zeros(n, np.int64); c0 = crit(kind, fast); anneal(20, 0, kind, av0, fast, isv, pr, use, w, c0, 1.0, .1, 4.0, 6.0, per, bv, bs)
    W = w.sum(); best = None; r = 0; N = 1000; t0 = time.time()
    while time.time() - t0 < secs or best is None:
        t1 = time.time(); rn = np.random.default_rng(seed * 77 + r); c, m = anneal(N, seed * 1000 + r, kind, av0, fast, isv, pr, use, w, c0 + rn.normal(0, 3, n), W / 20, W / 2000, 4.0, float(rn.choice([3., 6., 10.])), per, bv, bs); dt = time.time() - t1; r += 1
        seq = [(int(a) if a >= 0 else None, int(b) if b >= 0 else None) for a, b in zip(bv[:m], bs[:m])]; ok = p.regs(seq) is not None
        if ok and (best is None or c < best[0] - 1e-9 or c < best[0] + 1e-9 and p.maxreg < best[2]): best = (c, seq, p.maxreg)
        if verbose: print('  run %d N %d: %.3f (best %.3f) %.1f s' % (r, N, c / W, best[0] / W if best else 0, dt), flush=True)
        N = max(300, int(N * max(.2, min(5, (secs / 8) / max(.01, dt)))))
    return best, evaluate(p, best[1])[1]
if __name__ == '__main__':
    A = sys.argv[1:]; secs = float(A[0]) if A else 20; name = next((a for a in A[1:] if a.isdigit()), ''); forms = [a for a in A if a in FL] or list(FL)
    for v in ('K', 'S', 'R'):
        for fn in forms:
            p = plan('E' if fn == 'exact' and v == 'K' else v, FL[fn]); old = pickle.load(open('@BO3@/build/wf2/attack_vp/src_vp/sched_%s_%s.pkl' % (v, fn), 'rb'))[2]; c0, o = evaluate(p, old); p.regs(old); r0 = p.maxreg
            b, per = search(p, secs if v != 'R' else 2, verbose='-v' in A); print('%s %-4s first order: mean %.2f cycles, %d registers | new: %.2f cycles, %d registers | per program instructions/cycles first %s new %s' % (v, fn, c0, r0, b[0] / sum(p.w), b[2], ' '.join('%d/%.0f' % tuple(x) for x in o), ' '.join('%d/%.0f' % tuple(x) for x in per)), flush=True)
            if 'write' in A: nm = fn + name; pickle.dump((v, nm, b[1]), open('@BO3@/build/wf2/attack_vp/src_vp/sched_%s_%s.pkl' % (v, nm), 'wb'))
