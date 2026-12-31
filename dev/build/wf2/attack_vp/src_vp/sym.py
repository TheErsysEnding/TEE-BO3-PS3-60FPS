"""Component by component: what does every output of a vertex program calculate? Expression graph with value numbering (commutative operations sorted).
sym.py stat = how many different formulas exist per output over all programs of the map"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_vp/src_vp')
from vpx import *
class Graph:
    def __init__(s): s.K = {}; s.N = []
    def n(s, *k):
        if k not in s.K: s.K[k] = len(s.N); s.N.append(k)
        return s.K[k]
    def lit(s, x): return s.n('L', float(np.float32(x)))
    def neg(s, a):
        k = s.N[a]
        if k[0] == 'NEG': return k[1]
        if k[0] == 'L': return s.lit(-k[1])
        return s.n('NEG', a)
    def val(s, a): k = s.N[a]; return k[1] if k[0] == 'L' else None
    def mul(s, a, b):
        x, y = s.val(a), s.val(b)
        if x is not None and y is not None: return s.lit(np.float32(x) * np.float32(y))
        for p, q in ((x, b), (y, a)):
            if p == 0: return s.lit(0)
            if p == 1: return q
            if p == -1: return s.neg(q)
        sg = 0
        if s.N[a][0] == 'NEG': a = s.N[a][1]; sg ^= 1
        if s.N[b][0] == 'NEG': b = s.N[b][1]; sg ^= 1
        r = s.n('MUL', *sorted((a, b))); return s.neg(r) if sg else r
    def add(s, a, b):
        x, y = s.val(a), s.val(b)
        if x is not None and y is not None: return s.lit(np.float32(x) + np.float32(y))
        if x == 0: return b
        if y == 0: return a
        return s.n('ADD', *sorted((a, b)))
def symbolic(P, consts, bits=0, start=None, G=None, bones=None):
    """follows one way through the program (jumps on branch bits known, jumps on conditions not allowed); consts {4*n+c: word}; returns (graph, {(output, component): node})"""
    G = G or Graph(); R = {}; O = {}; CCR = {}; A = {}; pc = 0; cnt = 0
    lits = {k: G.lit(f32(v)) for k, v in consts.items()}
    def get(q, i, c):
        j = q.sw[c]
        if q.t == 'R': v = R.get((q.r, j)); assert v is not None, 'reads undefined R%d.%s' % (q.r, X[j])
        elif q.t == 'v': v = G.n('IN', IN[q.r], j)
        elif i.ix: v = G.n('BONE', q.r, A[i.ix], j)
        else: v = lits.get(4 * q.r + j); v = G.n('C', q.r, j) if v is None else v
        if q.ab: x = G.val(v); v = G.lit(abs(x)) if x is not None else G.n('ABS', G.N[v][1] if G.N[v][0] == 'NEG' else v)
        return G.neg(v) if q.neg else v
    while True:
        i = P[pc]; pc += 1; cnt += 1; assert cnt < 1000; res = []; jump = None
        ok = [None] * 4
        if i.test and i.cond != 7: ok = [(i.cond, CCR.get((i.ccr, i.csw[c]), G.n('UNDEF'))) for c in range(4)]
        if i.vo:
            S = [i.src[k] for k in ARGS.get(i.vo, [0, 1])]; op = i.vo; r = {}
            dots = {'DP3': 3, 'DPH': 3, 'DP4': 4}.get(op)
            if dots:
                t = [G.mul(get(S[0], i, c), get(S[1], i, c)) for c in range(dots)]
                if op == 'DPH': t.append(get(S[1], i, 3))
                v = G.n('SUM', *sorted(t)); r = {c: v for c in range(4)}
            else:
                for c in range(4):
                    if not i.vm >> c & 1: continue
                    a = [get(q, i, c) for q in S]
                    if op == 'MOV': v = a[0]
                    elif op == 'MUL': v = G.mul(*a)
                    elif op == 'ADD': v = G.add(*a)
                    elif op == 'MAD': v = G.add(G.mul(a[0], a[1]), a[2])
                    elif op in ('MIN', 'MAX'): v = G.n(op, *sorted(a))
                    elif op == 'TXL': v = G.n('TXL', *[get(S[0], i, k) for k in range(4)], c)
                    else: v = G.n(op, *a)
                    r[c] = v
            if i.sat: r = {c: G.n('SAT', v) for c, v in r.items()}
            res.append((r, i.vm, i.vd, i.out if i.vout else None, i.ccw, op == 'ARL'))
        if i.so in BRANCH:
            if i.so == 'BRB': jump = (bits >> i.bit & 1) == i.bval
            elif i.so == 'BRI':
                assert i.cond == 7, 'conditional jump'; jump = True
            else: raise AssertionError(i.so)
        elif i.so:
            q = i.src[2]
            if i.so == 'MOV': r = {c: get(q, i, c) for c in range(4)}
            else:
                v = G.n(i.so, get(q, i, 0)); v = G.n('SAT', v) if i.sat else v; r = {c: v for c in range(4)}
            res.append((r, i.sm, i.sd, i.out if not i.vout else None, 0, False))
        for r, m, rd, od, cw, addr in res:
            for c in range(4):
                if not m >> c & 1: continue
                if addr: A[rd, c] = r[c]; continue
                for D, k in ((R, rd), (O, od)):
                    if k is None: continue
                    if ok[c] is None: D[k, c] = r[c]
                    else: D[k, c] = G.n('SEL', ok[c][0], ok[c][1], r[c], D.get((k, c), G.n('UNDEF')))
                if cw: CCR[i.ccr, c] = r[c]
        if jump: pc = i.target; continue
        if i.end: return G, O, cnt
def fmt(G, a, depth=99):
    k = G.N[a]
    if k[0] == 'L': return '%g' % k[1]
    if k[0] == 'IN': return 'v.%s.%s' % (k[1], X[k[2]])
    if k[0] == 'C': return 'c%d.%s' % (k[1], X[k[2]])
    if k[0] == 'BONE': return 'row%d[%s].%s' % (k[1], fmt(G, k[2]), X[k[3]])
    if depth == 0: return '..'
    q = [fmt(G, x, depth - 1) for x in k[1:]] if k[0] not in ('SEL',) else ['cc%d' % k[1]] + [fmt(G, x, depth - 1) for x in k[2:]]
    if k[0] == 'MUL': return '%s*%s' % tuple(q)
    if k[0] == 'ADD': return '(%s + %s)' % tuple(q)
    if k[0] == 'SUM': return '(' + ' + '.join(q) + ')'
    if k[0] == 'NEG': return '-' + q[0]
    return '%s(%s)' % (k[0], ', '.join(q))
if __name__ == '__main__':
    from vplib import *; from scanall import findall
    P = findall(Mem().snap('fire')); G = Graph(); F = collections.defaultdict(lambda: collections.defaultdict(list)); bad = collections.Counter()
    for a, p in sorted(P.items()):
        I = [decode(w) for w in p[0]]
        try: g, O, n = symbolic(I, p[1], bits=2, G=G)
        except AssertionError as x: bad[str(x)[:40]] += 1; continue
        for k, v in O.items(): F[k][v].append(a)
    print(len(P), 'programs, not followed:', dict(bad))
    for k in sorted(F): print('%s.%s: %d formulas: %s' % (OUT[k[0]], X[k[1]], len(F[k]), ' '.join('%d' % len(v) for v in sorted(F[k].values(), key=lambda t: -len(t))[:20])))
