"""select_.py: which paths become traces: out of the list of all executed instructions"""
import numpy as np, numba as nb
from prog import *
@nb.njit(cache=True)
def walk(path, head, off, ln, pcs, cold, run, ex, ent):
    """head[pc>>2] = trace or -1; cold[pc] = executed outside of traces, run[pc] = instructions executed outside after an entry at pc, ent = number of such entries, ex[off[t]+j] = traces left in front of position j"""
    n = len(path); i = 0; e = -1; inside = 0
    while i < n:
        t = head[path[i]]
        if t >= 0:
            o = off[t]; L = ln[t]; j = 0
            while j < L and i + j < n and path[i + j] == pcs[o + j]: j += 1
            ex[o + t + j] += 1; i += j; inside += j; e = -1
        else:
            if e < 0: e = path[i]; ent[e] += 1
            cold[path[i]] += 1; run[e] += 1; i += 1
    return inside
class Trace: pass
class Selector:
    def __init__(s, prog, path, **o):
        s.p = prog; s.path = path; s.T = []; s.head = np.full(0x10000, -1, np.int32); s.opt = dict(maxlen=1400, keep=0.25, mincount=8, unroll=260, unkeep=0.72, reps=6); s.opt.update(o); s.pos = None; s.avoid = s.opt.pop('avoid', None) or set()
    def arrays(s):
        off = np.zeros(max(1, len(s.T)), np.int64); ln = np.zeros(max(1, len(s.T)), np.int64); a = []; k = 0
        for j, t in enumerate(s.T): off[j] = k; ln[j] = len(t.pcs); a += [x >> 2 for x in t.pcs]; k += len(t.pcs)
        return off, ln, np.array(a or [0], np.uint16)
    def stat(s):
        off, ln, pcs = s.arrays(); s.cold = np.zeros(0x10000, np.int64); s.run = np.zeros(0x10000, np.int64); s.ent = np.zeros(0x10000, np.int64); ex = np.zeros(len(pcs) + len(s.T) + 2, np.int64)
        ins = walk(s.path, s.head, off, ln, pcs, s.cold, s.run, ex, s.ent)
        for j, t in enumerate(s.T): t.ex = ex[off[j] + j: off[j] + j + len(t.pcs) + 1].copy(); t.count = int(t.ex.sum()); t.work = int((t.ex * np.arange(len(t.ex))).sum())
        return ins / len(s.path)
    def entries(s, h):
        """positions in the path where a trace beginning at h would be entered (outside of the other traces)"""
        off, ln, pcs = s.arrays(); return occ(s.path, s.head, off, ln, pcs, h >> 2)
    def build(s, h):
        """follow the most frequent way from h"""
        o = s.opt; I = s.entries(h)
        if len(I) == 0: return None
        P = s.path; n0 = len(I); n = len(P); t = Trace(); t.head = h; t.pcs = []; t.cnt = []; t.follow = []; stack = []; pc = h; k = 0; seen = {}; cut = None; I = I.astype(np.int64)
        while True:
            c = tuple(stack); key = (c, pc)
            if k and pc != h and s.head[pc >> 2] >= 0 and len(I) < 0.9 * n0 and k > 40: break                     # another trace begins here
            if k and key in seen and seen[key][0] >= 1:
                if pc == h and not c:
                    if k > o['unroll'] or len(I) < o['unkeep'] * n0: break
                elif seen[key][0] >= o['reps']: cut = seen[key][1]; break                                          # a long loop inside: it becomes a trace of its own, stop in front of it
            if k and pc in s.avoid: break
            r = seen.setdefault(key, [0, k]); r[0] += 1
            t.pcs.append(pc); t.cnt.append(len(I)); i = s.p.ins(pc); k += 1
            if i.op in ('brsl', 'brasl', 'bisl'): stack.append(pc + 4)
            I = I[I + k < n]
            if len(I) == 0: t.pcs.pop(); t.cnt.pop(); break
            x = P[I + k]
            if (x == x[0]).all(): nx = int(x[0])
            else: q = np.bincount(x); nx = int(q.argmax()); I = I[x == nx]
            nx <<= 2
            if i.op == 'bi' or (i.op in ('biz', 'binz', 'bihz', 'bihnz') and nx != pc + 4):
                if stack and stack[-1] == nx: stack.pop()
                elif stack: stack = []
                else: stack = []
            pc = nx
            if len(I) < o['keep'] * n0 or len(I) < o['mincount'] or k >= o['maxlen']: break
        t.endpc = pc
        if cut is not None and cut > 0: t.endpc = t.pcs[cut]; t.pcs = t.pcs[:cut]; t.cnt = t.cnt[:cut]
        return t
    def nextpcs(s): pass
    def add(s, t): s.head[t.head >> 2] = len(s.T); s.T.append(t)
    def renum(s):
        s.head[:] = -1
        for j, t in enumerate(s.T): s.head[t.head >> 2] = j
@nb.njit(cache=True)
def occ(path, head, off, ln, pcs, h):
    n = len(path); i = 0; r = []
    while i < n:
        if path[i] == h: r.append(i)
        t = head[path[i]]
        if t >= 0:
            o = off[t]; L = ln[t]; j = 0
            while j < L and i + j < n and path[i + j] == pcs[o + j]: j += 1
            i += j
        else: i += 1
    return np.array(r, dtype=np.int64)
def candidates(prog, path):
    """loop heads and entries of functions"""
    c = set(); hit = np.bincount(path, minlength=0x10000)
    for k in np.nonzero(hit)[0]:
        pc = int(k) << 2; i = prog.ins(pc)
        if i.op in ('brsl', 'brasl'): c.add(target(i, pc))
        elif i.op in ('br', 'brz', 'brnz', 'brhz', 'brhnz') and target(i, pc) <= pc: c.add(target(i, pc))
    return c
def choose(prog, path, rounds=300, cover=0.985, minwork=1500, dens=10, budget=30000, verbose=0, **o):
    """greedy: always the trace that takes over the most work; every trace costs about 15 instructions at each entry"""
    import heapq
    s = Selector(prog, path, **o); s.stat(); C = candidates(prog, path); H = []; size = 0
    def score(t): return sum(t.cnt) - 15 * t.cnt[0]
    for h in C: heapq.heappush(H, (-(1 << 60), h))
    tried = {}
    while H and size < budget and len(s.T) < rounds:
        w, h = heapq.heappop(H)
        if s.head[h >> 2] >= 0 or h in s.avoid: continue
        t = s.build(h); g = score(t) if t and len(t.pcs) >= 6 else 0
        if g < minwork: continue
        if H and g < -H[0][0]: heapq.heappush(H, (-g, h)); continue
        s.add(t); c = s.stat(); size += len(t.pcs)
        for q in np.nonzero(s.ent)[0]:                                                      # places where traces are left: new candidates
            pc = int(q) << 2
            if s.ent[q] >= 20 and pc not in C: C.add(pc); heapq.heappush(H, (-(1 << 60), pc))
        if verbose: print('%3d head %5x  length %4d  entered %6d  work %8d  covered %.2f %%  size %d' % (len(s.T) - 1, h, len(t.pcs), t.count, t.work, 100 * c, size))
        if c > cover: break
    while True:                                                                              # throw out traces that do little for their length
        s.stat(); w = [(t.work / (len(t.pcs) + 20), j) for j, t in enumerate(s.T)]; w.sort()
        if not w or w[0][0] >= dens: break
        s.T.pop(w[0][1]); s.renum()
    s.cover = s.stat(); return s
if __name__ == '__main__':
    import time; from lst import image; k = sys.argv[1]; te = {'phys': 0x15940, 'coll': 0x12b30}[k]
    t0 = time.time(); p = Prog(image(k), text_end=te).analyse(); print('liveness rounds', p.rounds, 'alive behind calls', [r for r in range(128) if p.retlive >> r & 1][:20], '%.1f s' % (time.time() - t0))
    path = np.fromfile('../path_%s.bin' % k, np.uint16); s = choose(p, path, verbose=1); print('covered %.2f %% with %d traces, %d instructions; %.1f s' % (100 * s.cover, len(s.T), sum(len(t.pcs) for t in s.T), time.time() - t0))
    for t in sorted(s.T, key=lambda t: -t.work): print('  %5x len %4d count %6d work %8d (%.1f %%) at end %d' % (t.head, len(t.pcs), t.count, t.work, 100 * t.work / len(path), t.ex[-1]))
