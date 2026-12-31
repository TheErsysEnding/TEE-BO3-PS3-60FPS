"""Whole figure programs, original against both ways of the third version, with random vertices, matrices and code constants: every output must be the same.
vpemu3.py [folder of the memory copies]"""
import sys, re, random, glob, math; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import vpheap; from vpopt3 import *
def lit(x): return x
def run(prog, K, V, bits, tex, bones):
    """K = {constant: 4 floats}; returns outputs, steps"""
    R = {}; A = [0] * 4; CC = [0.] * 4; OUTP = {}; pc = 0; n = 0
    def src(t):
        neg = t.startswith('-'); t = t[1:] if neg else t
        m = re.fullmatch(r'(\|?)(R\d+|v\.\w+?|c\[\d+(?:\+A0\.[xyzw])?\])\|?(?:\.([xyzw]+))?', t); assert m, t; ab, o, s = m[1], m[2], m[3] or 'xyzw'; s = s * 4 if len(s) == 1 else s + s[-1] * (4 - len(s))
        if o[0] == 'R': v = R.get(int(o[1:]), [None] * 4)
        elif o[0] == 'v': v = V[o[2:]]
        else:
            k = re.match(r'c\[(\d+)(?:\+A0\.(.))?', o); i = int(k[1]) + (A[X.index(k[2])] if k[2] else 0); v = bones[i] if i < 366 else K[i]
        v = [v[X.index(c)] for c in s]; v = [None if x is None else abs(x) for x in v] if ab else v; return [None if x is None else -x for x in v] if neg else v
    def f(fn, *a):
        return [None if any(x is None for x in q) else fn(*q) for q in zip(*a)]
    while True:
        n += 1; assert n < 600; w = prog[pc]; t, en = dec(w); jump = None; res = []; pc += 1; m = re.search(r' \(cond (\d)\.([xyzw]{4})\)$', t); ok = [True] * 4
        if m:
            t = t[:m.start()]; k = int(m[1]); ok = [bool(k >> (0 if CC[X.index(c)] < 0 else 1 if CC[X.index(c)] == 0 else 2) & 1) for c in m[2]]
        for part in t.split(' ; '):
            m = re.fullmatch(r'(\w+) ([^,]*), (.*)', part); op, d, a = m.groups(); sat = op.endswith('_sat'); op = op[:-4] if sat else op
            if op in ('BRB', 'BRI'):
                target = (w[2] & 63) << 3 | w[3] >> 29; k = w[0] >> 10 & 7; x = CC[w[0] >> 8 & 3]
                if op == 'BRB' and (bits >> (w[3] >> 23 & 31) & 1) == (w[3] >> 28 & 1) or op == 'BRI' and k >> (0 if x < 0 else 1 if x == 0 else 2) & 1: jump = target
                continue
            S = [src(x) for x in a.split(', ')]; dot = lambda k: sum(x * y for x, y in zip(S[0][:k], S[1][:k]))
            if op == 'MOV': r = S[0]
            elif op == 'MUL': r = f(lambda x, y: x * y, *S)
            elif op == 'ADD': r = f(lambda x, y: x + y, *S)
            elif op == 'MAD': r = f(lambda x, y, z: x * y + z, *S)
            elif op == 'DP3': r = [dot(3)] * 4
            elif op == 'DPH': r = [dot(3) + S[1][3]] * 4
            elif op == 'DP4': r = [dot(4)] * 4
            elif op == 'MIN': r = f(min, *S)
            elif op == 'MAX': r = f(max, *S)
            elif op == 'SLT': r = f(lambda x, y: float(x < y), *S)
            elif op == 'SGE': r = f(lambda x, y: float(x >= y), *S)
            elif op == 'SSG': r = f(lambda x: float((x > 0) - (x < 0)), S[0])
            elif op == 'FRC': r = f(lambda x: x - math.floor(x), S[0])
            elif op == 'RCP': r = [1 / S[0][0]] * 4
            elif op == 'RSQ': r = [1 / math.sqrt(abs(S[0][0]))] * 4
            elif op == 'EX2': r = [2. ** max(-100, min(100, S[0][0]))] * 4
            elif op == 'TXL': r = tex(S[0])
            elif op == 'ARL': r = [int(x // 1) for x in S[0]]
            else: raise Exception(part)
            if sat: r = f(lambda x: min(1., max(0., x)), r)
            res += [(x, r) for x in d.split('/')]
        for d, r in res:
            m = re.fullmatch(r'(R\d+|A0|CC|[A-Z]+\d?)(?:\.([xyzw]+))?', d); assert m, d; q = A if m[1] == 'A0' else CC if m[1] == 'CC' else R.setdefault(int(m[1][1:]), [None] * 4) if re.fullmatch(r'R\d+', m[1]) else OUTP.setdefault(m[1], [None] * 4)
            for i, c in enumerate(X):
                if (not m[2] or c in m[2]) and ok[i]: q[i] = r[i]
        if jump is not None: pc = jump
        elif en: return OUTP, n
if __name__ == '__main__':
    D = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/heap'; g = glob.glob; vpheap.glob.glob = lambda p: g(p.replace('@BO3@/build/heap', D)); P = vpheap.load(); rnd = random.Random(5); ok = 0; cnt = collections.Counter(); worst = 0
    for ad, q in sorted(P.items()):
        if not any(w[1] >> 22 & 31 == 25 for w in q[0]): continue
        W, N, F = level3(q[0], q[1]); W2 = level2(q[0], q[1])[0]
        for t in range(10):
            B = [[rnd.uniform(-1, 1) for i in range(3)] + [rnd.uniform(-60, 60)] for i in range(366)]; bone = [rnd.randrange(122) for i in range(4)]; two = t & 1; wt = [rnd.random() + .01 for i in range(4)]
            if two: wt[2] = wt[3] = 0; wt[0] = 1 - wt[1]; bone[2:] = [0, 0]
            else: wt = [x / sum(wt) for x in wt]
            def tex(s): i = s[0] * 1024 - .5; assert abs(i - round(i)) < 1e-3 and 0 <= round(i) < 366 and s[3] == 0, s; return B[round(i)]
            V = {k: [rnd.uniform(-1, 1) for i in range(4)] for k in 'wgt nrm col0 col1 fog psz bidx t0 t1 t2 t3 t4 t5'.split()}; V.update(t7=[float(x) for x in bone], t6=wt, pos=[rnd.uniform(-1, 1) for i in range(3)] + [rnd.choice([1., -1.])])
            KK = {i: [rnd.uniform(-2, 2) for j in range(4)] for i in range(366, 512)}; KK.update({376: [1., 0, 0, 0], 377: [0, 1., 0, 0], 378: [0, 0, 1., 0], 379: [rnd.uniform(-900, 900) * (t % 3 > 0) for j in range(3)] + [1.]}); K0 = {k: list(v) for k, v in KK.items()}; K1 = {k: list(v) for k, v in KK.items()}
            for src, dst in ((q[1], K0), (N, K1)):
                for k, v in src.items():
                    if 366 <= k >> 2 < 512: dst[k >> 2][k & 3] = f32(v)
            a, n0 = run(q[0], K0, V, two, tex, None); c2, m2 = run(W2, K1, V, two | 2, None, B); b_, n1 = run(W, K1, V, two, tex, None); c, n2 = run(W, K1, V, two | 2, None, B); assert set(a) == set(b_) == set(c), ad
            for o in a:
                for i in range(4):
                    x = a[o][i]
                    for y in (b_[o][i], c[o][i]):
                        assert (x is None) == (y is None), ('%x' % ad, o, i, x, y)
                        if x is not None: e = abs(x - y) / (1e-3 + max(abs(z) for z in a[o] if z is not None)); worst = max(worst, e); assert e < 1e-6, ('%x' % ad, o, i, x, y)
            cnt[len(q[0]), two, n0, m2, n2] += 1
        ok += 1
    print(ok, 'Programme geben bei allen Ausgaengen dasselbe, groesste Abweichung %.1e; Schritte (Laenge, zwei Gewichte?, Original, Stufe 2, Stufe 3):' % worst, sorted(cnt)[::7])
