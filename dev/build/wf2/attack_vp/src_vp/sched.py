"""Finds a good order for ALL lines of superops.py at once: a list of instructions of which every program takes the ones its features need (the C part only filters).
sched.py [seconds] : searches with random restarts, writes sched_<variant>.pkl"""
import sys, re, random, pickle, time; sys.path.insert(0, '@BO3@/build/wf2/attack_vp/src_vp')
from vpx import *; from vpgen import comps, Op, F, SAFE, FULL, PAIRV, BONES, ROWS, texway, finish; import superops as SO
OUTN = set(OUT)
class O: __slots__ = ('ins', 'dv', 'dm', 'sv', 'tie', 'n', 'out', 'cc', 'feat', 'need', 'txt')
def parse(variant, text):
    L = []
    for l in text.strip().split('\n'):
        if l[0] not in {'K': '*KD', 'E': '*KE'}.get(variant, '*' + variant): continue
        l, _, ft = l.partition('@'); d, r = l[1:].split(None, 1); m = re.match(r'(\w+)(?:\.(\w+))?$', d); op = r.split()[0]; body = r[len(op):].rstrip(); names = []
        def rep(x):
            n = x[0]
            if re.fullmatch(r'c\d+', n): return 'c[%s]' % n[1:]
            if n not in names: names.append(n)
            return 'R%d' % names.index(n)
        body = re.sub(r'(?<![\w.])(?!v\.)(?!(?:EQ|NE|LT|GE|GT|LE)\.)[A-Za-z]\w*', rep, body); isout = m[1] in OUTN
        dst = 'CC' if m[1] == 'CC' else m[1] if isout else 'R62'
        i = assemble('%s %s%s,%s' % (op, dst, '.' + m[2] if m[2] else '', body)); o = O(); o.ins = i; o.dv = None if isout else m[1]; o.dm = i.sm if i.so else i.vm; o.sv = []; o.out = m[1] if isout else None; o.cc = m[1] == 'CC'; o.feat = ft.strip() or None; o.txt = l
        for k in range(3):
            q = i.src[k]
            if q is not None and q.t == 'R': o.sv.append((k, names[q.r], comps(q, i, k)))
        o.tie = i.test; L.append(o); o.n = len(L) - 1; o.need = set()
    return L
def demand(L, feats, fixed):
    """numbers of the operations that the given features need"""
    need = {}; use = set()
    for o in reversed(L):
        if o.out:
            if o.feat not in feats: continue
        else:
            b = need.get(o.dv, 0) & o.dm
            if not b: continue
            if not o.tie: need[o.dv] &= ~b
        use.add(o.n)
        if o.tie: need['CC'] = need.get('CC', 0) | 1 << o.ins.csw[0]
        for k, n, c in o.sv:
            if n not in fixed: need[n] = need.get(n, 0) | c
    left = {k: v for k, v in need.items() if v}; assert not left, ('no source', left, feats); return use
class Plan:
    def __init__(s, variant, text, fl, fixed, sets):
        """sets = [(weight, features)]: the programs the order is made for"""
        s.v, s.fl, s.fixed, s.sets = variant, fl, fixed, sets; L = parse(variant, text); s.feats = sorted({o.feat for o in L if o.feat})
        if fl.dual:                                          # the copy of a value into an output goes into the operation that makes the value
            for o in list(L):
                if o.out and o.ins.vo == 'MOV' and len(o.sv) == 1 and not o.ins.test and [o.ins.src[0].sw[c] for c in range(4) if o.dm >> c & 1] == [c for c in range(4) if o.dm >> c & 1] and not o.ins.src[0].neg:
                    p = [x for x in L if x.dv == o.sv[0][1] and x.dm & o.dm]
                    if len(p) == 1 and p[0].dm & o.dm == o.dm and p[0].ins.vo and not p[0].tie and p[0].out is None and (p[0].dm == o.dm or True):
                        q = p[0]; x = [y for y in L if y is not q and y is not o and y.out == o.out and y.feat == o.feat]
                        if x: continue
                        if q.dm != o.dm: continue
                        q.out = o.out; q.feat = o.feat; L.remove(o)
            for k, o in enumerate(L): o.n = k
        s.L = L; n = len(L)
        for f in s.feats:
            for k in s.dem([f]): L[k].need.add(f)
        s.deps = [set() for _ in L]
        for a in range(n):
            for b in range(a):
                x, y = L[a], L[b]
                if y.dv and any(nm == y.dv and c & y.dm for k, nm, c in x.sv): s.deps[a].add(b)
                if x.dv and x.dv == y.dv and x.tie and x.dm & y.dm: s.deps[a].add(b)
                if x.tie and y.cc: s.deps[a].add(b)
                if x.dv and any(nm == x.dv and c & x.dm for k, nm, c in y.sv): s.deps[a].add(b)
                if x.out and x.out == y.out and x.feat == y.feat and x.dm & y.dm: s.deps[a].add(b)      # an output written twice: the later line wins
        s.succ = [[b for b in range(n) if a in s.deps[b]] for a in range(n)]
        s.use = [frozenset(s.dem(f)) for w, f in sets]; s.w = [w for w, f in sets]
        s.pairs = [[False] * n for _ in range(n)]
        for a in range(n):
            for b in range(n):
                if L[a].ins.vo and L[b].ins.so and s.pairable(L[a], L[b]): s.pairs[a][b] = True
    def dem(s, feats):
        use = set()
        need = {}
        for o in reversed(s.L):
            own = o.out and o.feat in feats; b = need.get(o.dv, 0) & o.dm if o.dv else 0
            if not own and not b: continue
            if b and not o.tie: need[o.dv] &= ~b
            use.add(o.n)
            if o.tie: need['CC'] = need.get('CC', 0) | 1 << o.ins.csw[0]
            for k, n, c in o.sv:
                if n not in s.fixed: need[n] = need.get(n, 0) | c
        left = {k: v for k, v in need.items() if v}; assert not left, ('no source', left, feats); return use
    def pairable(s, v, q):
        i, j, fl = v.ins, q.ins, s.fl
        if i.vo in ('ADD', 'MAD') or i.test or j.test or i.sat or j.sat: return False
        if j.so == 'EX2' and not fl.ex2: return False
        if i.vo not in PAIRV and not fl.pair: return False
        cs = {x.r for x in i.src if x and x.t == 'c'} | {x.r for x in j.src if x and x.t == 'c'}; vs = {x.r for x in i.src if x and x.t == 'v'} | {x.r for x in j.src if x and x.t == 'v'}
        if len(cs) > 1 or len(vs) > 1: return False
        if v.dv and v.dv == q.dv: return False
        if v.dv and any(nm == v.dv for k, nm, c in q.sv) or q.dv and any(nm == q.dv for k, nm, c in v.sv): return False
        return True
    def run(s, prio):
        """list scheduler: order [(vector operation, scalar operation)]"""
        n = len(s.L); left = [len(d) for d in s.deps]; done = [0] * n; V = set(); S = set(); L = s.L
        for a in range(n):
            if not left[a]: (V if L[a].ins.vo else S).add(a)
        seq = []; m = n
        while m:
            best = None
            for a in S:
                for b in V:
                    if s.pairs[b][a]:
                        p = prio[a] * 1.0 + prio[b]
                        if best is None or p > best[0]: best = (p, b, a)
            if best: v, q = best[1], best[2]
            elif V: v = max(V, key=lambda b: s.vprio[b] + prio[b] * 0); q = None
            else: v = None; q = max(S, key=lambda b: prio[b])
            for a in (v, q):
                if a is None: continue
                (V if L[a].ins.vo else S).discard(a); done[a] = 1; m -= 1
            for a in (v, q):
                if a is None: continue
                for b in s.succ[a]:
                    left[b] -= 1
                    if not left[b]: (V if L[b].ins.vo else S).add(b)
            seq.append((v, q))
        return seq
    def cost(s, seq): return sum(w * sum(1 for v, q in seq if v in u or q in u) for w, u in zip(s.w, s.use))
    def regs(s, seq, limit=32):
        """registers for the whole list; None when there are not enough"""
        last = {}; free = [r for r in range(limit) if r not in s.fixed.values()]; R = dict(s.fixed); mx = 0
        for t, vs in enumerate(seq):
            for a in vs:
                if a is None: continue
                o = s.L[a]
                for k, nm, c in o.sv: last[nm] = t
                if o.dv and not o.cc: last[o.dv] = max(last.get(o.dv, t), t)
        for t, vs in enumerate(seq):
            for a in vs:
                if a is None: continue
                o = s.L[a]
                if o.dv and not o.cc and o.dv not in R:
                    if not free: return None
                    R[o.dv] = free.pop(0); mx = max(mx, R[o.dv])
            for nm, u in last.items():
                if u == t and nm in R and nm not in s.fixed: free.append(R[nm]); free.sort()
        s.maxreg = mx + 1; return R
    def search(s, secs, seed=1):
        rn = random.Random(seed); n = len(s.L); crit = [0] * n
        for a in range(n - 1, -1, -1):
            crit[a] += 1
            for b in s.deps[a]: crit[b] = max(crit[b], crit[a])
        t0 = time.time(); best = None; cur = [float(x) for x in crit]; s.vprio = cur[:]; k = 0; cv = cur[:]; cc = None; T = 1.0
        while time.time() - t0 < secs:
            p, q = cur[:], cv[:]
            for _ in range(rn.choice((1, 1, 2, 3, 6))): a = rn.randrange(n); (p if rn.random() < .5 else q)[a] += rn.gauss(0, 6)
            s.vprio = q; seq = s.run(p); c = s.cost(seq); k += 1; T = max(.02, 1 - (time.time() - t0) / secs)
            if cc is None or c <= cc or rn.random() < 2.718 ** (-(c - cc) / (T * .4)): cur, cv, cc = p, q, c
            if best is None or c < best[0]:
                if s.regs(seq) is not None: best = (c, seq)
        s.tries = k; return best
    def emit(s, seq):
        """[(instruction, features for the vector half, features for the scalar half, features for the output, output belongs to the scalar half)]"""
        R = s.regs(seq); E = []
        for v, q in seq:
            i = Ins(); nv = nq = no = frozenset()
            for a in (v, q):
                if a is None: continue
                o = s.L[a]; j = o.ins.copy(); sc = bool(j.so)
                for k, nm, c in o.sv: j.src[k].r = R[nm]
                for k in range(3):
                    if j.src[k] is not None: i.src[k] = j.src[k]
                if sc: i.so = j.so; i.sm = j.sm; i.sd = R[o.dv] if o.dv else None; i.sat |= j.sat; nq = frozenset(o.need)
                else: i.vo = j.vo; i.vm = j.vm; i.vd = R[o.dv] if o.dv and not o.cc else None; i.ccw = j.ccw; i.sat |= j.sat; nv = frozenset(o.need)
                if o.out: i.out = OUT.index(o.out); i.vout = 0 if sc else 1; no = frozenset([o.feat])
                if j.test: i.test = 1; i.cond = j.cond; i.csw = j.csw
            E.append((i, nv, nq, no))
        return E
def take(E, feats):
    """what the C part does: the instructions a program with these features needs"""
    feats = set(feats); c = []
    for i, nv, nq, no in E:
        v, q, o = nv & feats, nq & feats, no & feats
        if not v and not q: continue
        i = i.copy()
        if not v and i.vo: i.vo = None; i.vm = 0; i.vd = None; [i.src.__setitem__(k, None) for k in (0, 1)]
        if not q and i.so: i.so = None; i.sm = 0; i.sd = None; i.src[2] = i.src[2] if i.vo in ('ADD', 'MAD') else None
        if not o and i.out is not None: i.out = None; i.vout = 0
        c.append(i)
    return c
BASE = ['H', 'C', 'U', 'N', 'B', 'T', 'P', 'F', 'A', 'X']; WALL = ['H', 'C1', 'U', 'U1', 'N', 'B', 'T', 'P', 'F', 'V']
SETS = {'K': [(60, BASE), (25, BASE + ['M']), (2, ['H', 'C', 'U', 'N', 'F', 'X']), (2, ['H', 'C', 'U', 'N', 'F', 'X', 'M']), (6, ['H']), (1, BASE + ['M', 'G']), (1, ['H', 'C1', 'U', 'N', 'B', 'T', 'P', 'F', 'X']), (1, ['H', 'U'])],
        'S': [(23, BASE), (24, BASE + ['M']), (10, WALL), (3, WALL + ['M']), (9, ['H', 'C', 'U', 'N', 'B', 'T', 'M', 'P', 'F', 'D', 'XT']), (8, BASE + ['M', 'G']), (4, ['H', 'C', 'U', 'N', 'B', 'T', 'M', 'P', 'F', 'X', 'G']), (1, ['H', 'C', 'U', 'N', 'B', 'T', 'P', 'F', 'X', 'G']), (1, ['HZ', 'C', 'U', 'U1', 'N', 'F']), (1, ['HZ', 'C', 'U', 'N', 'B', 'T', 'M', 'P', 'F', 'A', 'X']), (1, ['H', 'C2', 'U', 'N', 'B', 'T', 'P', 'F', 'X'])],
        'R': [(1, ['H', 'U', 'R1'])]}
def plan(variant, fl): return Plan(variant, SO.RAIN if variant == 'R' else SO.OPS, fl, ROWS if variant in 'KE' else {}, SETS['K' if variant == 'E' else variant])
if __name__ == '__main__':
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else 20
    for v in ('K', 'S', 'R'):
        for fn, fl in (('safe', SAFE), ('dual', F(dual=1)), ('full', FULL)):
            p = plan(v, fl); c, seq = p.search(secs if v != 'R' else 1); R = p.regs(seq); print(v, fn, 'operations', len(p.L), 'instructions', len(seq), 'registers', p.maxreg, 'tries', p.tries, 'programs:', [sum(1 for a, b in seq if a in u or b in u) for u in p.use], 'vector operations', [sum(1 for a in u if p.L[a].ins.vo) for u in p.use], flush=True); pickle.dump((v, fn, seq), open('@BO3@/build/wf2/attack_vp/src_vp/sched_%s_%s.pkl' % (v, fn), 'wb'))
