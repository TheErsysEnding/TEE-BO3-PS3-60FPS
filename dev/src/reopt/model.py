"""model.py: time of a piece of straight code and a list scheduler, with the numbers of the cost model of src/ppc/ppcrun.c (set "game": fitted to recordings of the running game, both hardware threads busy).

An instruction for the model: class, registers or values it reads (with a mark for those that make an address), values it writes, memory cell. All in arrays, see pack()."""
import numpy as np, numba as nb
NAMES = 'nop fx fxrc cmp shift srai mulli mullw mulld divw divd ld ldmc st lfd stfd lvx stvx lvs resv sync isync dcbt dcbz fp fmr fcmp fdiv fsqrt vs vc vf ve vcmpr vp br bc blr bctr cr mtlr mflr mfcr mtcrf spr mc sc trap'.split()
C = {n: i for i, n in enumerate(NAMES)}
_fx = 'fx fxrc cmp shift srai mulli mullw mulld divw divd mfcr mtcrf spr mc trap'.split(); _ls = 'ld ldmc lfd stfd lvx stvx lvs sync isync dcbt dcbz'.split(); _br = 'br bc blr bctr cr mtlr mflr sc'.split(); _v = 'fp fmr fcmp fdiv fsqrt vs vc vf ve vcmpr vp'.split()
MASK = np.array([1 if n in _fx else 2 if n in _ls else 3 if n in ('st', 'resv') else 4 if n in _br else 0 for n in NAMES], np.int64)
VSU = np.array([1 if n in _v else 0 for n in NAMES], np.int64); MC = np.array([1 if n in ('shift', 'ldmc', 'mc') else 0 for n in NAMES], np.int64)
SMT, SPLIT, EACH, AGEN, LDAGEN, VQ, CRV, MCT, LHS = 4., 1., 1.3, 6.9, 1., 2., 51., 25., 123.
_l = dict(mulli=6.8, mullw=10.2, mulld=17., divw=36., divd=72., ld=6.4, ldmc=6.4, lfd=6.4, lvx=6.4, fp=14.7, fmr=14.7, fcmp=14.7, fdiv=108., fsqrt=123., vs=5.9, vcmpr=5.9, vp=5.9, vc=13.2, vf=17.6, ve=20.5, mfcr=34., mtcrf=2., spr=11., mflr=1., mtlr=1., cr=1., cmp=1., resv=195.)
LAT = np.array([_l.get(n, 4.4) for n in NAMES]); KIND = np.array([1 if n in ('ld', 'ldmc', 'lfd', 'lvx', 'resv') else 2 if n in _v else 0 for n in NAMES], np.int64)      # who makes the result: 0 integer side, 1 load, 2 vector / floating point unit
BUSY = np.array([_l[n] - (2 if n[0] == 'm' else 0) if n in ('mulli', 'mullw', 'mulld', 'divw', 'divd', 'mfcr') else 0. for n in NAMES]); STORE = np.array([1 if n in ('st', 'stfd', 'stvx') else 0 for n in NAMES], np.int64)
SDATA = np.array([1 if n in ('stfd', 'stvx') else 0 for n in NAMES], np.int64); LOAD = np.array([1 if n in ('ld', 'ldmc', 'lfd', 'lvx') else 0 for n in NAMES], np.int64); BC, BLR, SYNC = C['bc'], C['blr'], C['sync']
NS, ND = 8, 4


@nb.njit(cache=True)
def begin(i, t0, slot, mask, odd, cls, src, adr, ready, kind, busy):
    """when would instruction i start if it was the next one"""
    c = cls[i]; m = MASK[c]
    if odd and slot and not (m & mask) and not MC[c]: t = t0
    elif odd: t = t0 + SPLIT
    else: t = t0 + SMT
    t += EACH
    if MC[c]: t += MCT
    for q in range(NS):
        s = src[i, q]
        if s < 0: continue
        y = ready[s]; k = kind[s]
        if k == 2 and (VSU[c] or SDATA[c] and not adr[i, q]): continue                 # waits in the queue of the unit
        if adr[i, q]: y += AGEN if k == 0 else LDAGEN
        elif k == 3:                                                                  # integer compare: the branch does not wait; 4 = compare of the FPU
            if c == BC: continue
        elif k == 4: y += CRV
        if y > t: t = y
    if m & 1 and busy > t: t = busy
    return t


@nb.njit(cache=True)
def put(i, t, cls, src, dst, crd, cb, co, cs, ready, kind, st, sts, nst, vlast, vbusy):
    """instruction i starts at t: when are its results ready; -> number of stores, vlast, vbusy, busy"""
    c = cls[i]; done = t + LAT[c]; k = KIND[c]; busy = t + BUSY[c] if BUSY[c] > 0 else 0.
    if VSU[c]:
        x = max(t + VQ, vlast + 1)
        for q in range(NS):
            s = src[i, q]
            if s >= 0 and kind[s] == 2 and ready[s] > x: x = ready[s]
        if c == 27 or c == 28: x = max(x, vbusy); vbusy = x + LAT[c]
        vlast = x; done = x + LAT[c]
    if LOAD[c] and cs[i] > 0:
        for j in range(nst - 1, -1, -1):
            q = st[j]
            if cb[q] == cb[i] and co[q] < co[i] + cs[i] and co[i] < co[q] + cs[q]:
                if sts[j] > done: done = sts[j]
                break
    if STORE[c] and cs[i] > 0:
        x = t
        for q in range(NS):
            s = src[i, q]
            if s >= 0 and kind[s] == 2 and ready[s] > x: x = ready[s]
        st[nst] = i; sts[nst] = x + LHS; nst += 1
    for q in range(ND):
        s = dst[i, q]
        if s >= 0: ready[s] = done; kind[s] = (4 if k == 2 else 3) if crd[i, q] else k
    return nst, vlast, vbusy, busy


@nb.njit(cache=True)
def simul(order, n, nv, cls, src, adr, dst, crd, cb, co, cs, out, odd):
    """cycles of the instructions in this order; out = values that somebody needs behind the end; odd = 1: the first one lies at an odd word"""
    ready = np.full(nv + 1, -1e9); kind = np.zeros(nv + 1, np.int64); st = np.zeros(n + 1, np.int64); sts = np.zeros(n + 1); nst = 0; t = 0.; slot = 0; mask = 0; vlast = vbusy = busy = 0.
    for j in range(n):
        i = order[j]; t = begin(i, t, slot, mask, odd, cls, src, adr, ready, kind, busy); c = cls[i]
        nst, vlast, vbusy, b = put(i, t, cls, src, dst, crd, cb, co, cs, ready, kind, st, sts, nst, vlast, vbusy)
        if b > 0: busy = b
        slot = 1 if not odd and not MC[c] and c != SYNC else 0; mask = MASK[c]; odd ^= 1
    late = 0.
    for s in out:
        if ready[s] > t + 4: late = max(late, (ready[s] - t - 4) * (.25 if kind[s] == 2 else .5))
    return t + late


@nb.njit(cache=True)
def lsched(n, nv, cls, src, adr, dst, crd, cb, co, cs, ps, pe, prio, odd, mode):
    """list scheduler: always the instruction that can start first; ps/pe = edges (from, to); the last instruction stays the last"""
    ready = np.full(nv + 1, -1e9); kind = np.zeros(nv + 1, np.int64); st = np.zeros(n + 1, np.int64); sts = np.zeros(n + 1); nst = 0; t = 0.; slot = 0; mask = 0; vlast = vbusy = busy = 0.
    m = len(ps); npred = np.zeros(n, np.int64); head = np.full(n, -1); nxt = np.full(m, -1)
    for e in range(m): npred[pe[e]] += 1; nxt[e] = head[ps[e]]; head[ps[e]] = e
    done = np.zeros(n, np.bool_); order = np.zeros(n, np.int64)
    for j in range(n):
        best = -1; bt = 0.; bp = 0.
        for i in range(n):
            if done[i] or npred[i] or (i == n - 1 and j < n - 1): continue
            x = begin(i, t, slot, mask, odd, cls, src, adr, ready, kind, busy); p = prio[i]
            if mode == 1: x = max(x, t + 5.3)                                          # do not look at the pairs
            elif mode == 2: p = 0.
            if best < 0 or x < bt - 1e-9 or x < bt + 1e-9 and p > bp + 1e-9: best = i; bt = x; bp = p
        if best < 0: return order, False
        i = best; t = begin(i, t, slot, mask, odd, cls, src, adr, ready, kind, busy); c = cls[i]; order[j] = i; done[i] = True
        nst, vlast, vbusy, b = put(i, t, cls, src, dst, crd, cb, co, cs, ready, kind, st, sts, nst, vlast, vbusy)
        if b > 0: busy = b
        slot = 1 if not odd and not MC[c] and c != SYNC else 0; mask = MASK[c]; odd ^= 1
        e = head[i]
        while e >= 0: npred[pe[e]] -= 1; e = nxt[e]
    return order, True


@nb.njit(cache=True)
def priority(n, cls, ps, pe, pl):
    """longest way to the end; the edges go from smaller to larger numbers only if order is a valid order, so go round until nothing changes"""
    p = np.zeros(n); ch = True; r = 0
    while ch and r < n + 2:
        ch = False; r += 1
        for e in range(len(ps) - 1, -1, -1):
            x = p[pe[e]] + pl[e]
            if x > p[ps[e]] + 1e-9: p[ps[e]] = x; ch = True
    return p, not ch
