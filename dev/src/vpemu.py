"""Checks the rewritten figure programs by calculation: the bone part of the original (both kinds of vertices) against both ways of the new program,
with random vertices and matrices.  vpemu.py [folder of the memory copies]"""
import sys, re, random, struct, glob; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import vpheap; from vpopt import *
def run(prog, C, V, bits, tex, stop, consts):
    """runs from instruction 0 to stop; C = constants of the block, consts = {index: 4 floats} of the bones; returns registers, number of steps"""
    R = {}; A = [0] * 4; CC = [0.] * 4; pc = 0; n = 0
    def src(t):
        neg = t.startswith('-'); t = t[1:] if neg else t; ab = t.startswith('|'); sw = 'xyzw'
        m = re.fullmatch(r'\|?(R\d+|v\.\w+?|c\[\d+(?:\+A0\.[xyzw])?\])\|?(?:\.([xyzw]+))?', t); assert m, t; o, sw = m[1], m[2] or 'xyzw'; sw = sw * 4 if len(sw) == 1 else sw + sw[-1] * (4 - len(sw))
        if o[0] == 'R': v = R[int(o[1:])]
        elif o[0] == 'v': v = V[o[2:]]
        else:
            k = re.match(r'c\[(\d+)(?:\+A0\.(.))?', o); i = int(k[1]) + (A[X.index(k[2])] if k[2] else 0); v = consts[i] if i < 372 else [f32(C[4 * i + j]) if 4 * i + j in C else 1e9 for j in range(4)] if i != 392 else V['c392']
        v = [v[X.index(c)] for c in sw]; v = [abs(x) for x in v] if ab else v; return [-x for x in v] if neg else v
    while pc != stop:
        n += 1; assert n < 400; w = prog[pc]; t, en = dec(w); jump = None; res = []; pc += 1
        for part in t.split(' ; '):
            m = re.fullmatch(r'(\w+) ([^,]*), (.*)', part); op, d, a = m.groups()
            if op in ('BRB', 'BRI'):
                target = (w[2] & 63) << 3 | w[3] >> 29
                k = w[0] >> 10 & 7; x = CC[w[0] >> 8 & 3]                          # condition: 1 less, 2 equal, 4 greater than zero
                if op == 'BRB' and (bits >> (w[3] >> 23 & 31) & 1) == (w[3] >> 28 & 1) or op == 'BRI' and k >> (0 if x < 0 else 1 if x == 0 else 2) & 1: jump = target
                continue
            S = [src(x) for x in a.split(', ')]
            if op == 'MOV': r = S[0]
            elif op == 'MUL': r = [x * y for x, y in zip(*S)]
            elif op == 'ADD': r = [x + y for x, y in zip(*S)]
            elif op == 'MAD': r = [x * y + z for x, y, z in zip(*S)]
            elif op == 'TXL': r = tex(S[0])
            elif op == 'ARL': r = [int(x // 1) for x in S[0]]
            else: raise Exception(part)
            res.append((d, r))
        for d, r in res:
            m = re.fullmatch(r'(R\d+|A0|CC)(?:\.([xyzw]+))?', d); assert m, d; q = A if m[1] == 'A0' else CC if m[1] == 'CC' else R.setdefault(int(m[1][1:]), [1e9] * 4)
            for i, c in enumerate(X):
                if not m[2] or c in m[2]: q[i] = r[i]
        if jump is not None: pc = jump
    return R, n
if __name__ == '__main__':
    D = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/heap'; g = glob.glob; vpheap.glob.glob = lambda p: g(p.replace('@BO3@/build/heap', D)); P = vpheap.load(); rnd = random.Random(3); ok = 0; cnt = set()
    for ad, q in sorted(P.items()):
        if not any(w[1] >> 22 & 31 == 25 for w in q[0]): continue
        W, N, O = level2(q[0], q[1]); M = match(q[0], q[1]); end = len(O); cc = 0
        for w in q[0][99:]:                                                  # conditions behind the bone part must come from there
            z = dec(w)[0]; assert cc or '(cond' not in z, '%x' % ad; cc |= 'CC' in z
        for t in range(12):
            B = [[rnd.uniform(-50, 50) for i in range(4)] for i in range(372)]; bone = [rnd.randrange(122) for i in range(4)]; two = t & 1
            wt = [rnd.random() for i in range(4)]
            if t % 4 == 2: wt[3] = 0; bone[3] = 0
            if t % 4 == 0 and t > 4: wt[1:] = [0, 0, 0]; bone[1:] = [0, 0, 0]
            if two: wt[2] = wt[3] = 0; wt[0] = 1 - wt[1]; bone[2:] = [0, 0]
            else: wt = [x / sum(wt) for x in wt]
            def tex(s): i = s[0] * 1024 - .5; assert abs(i - round(i)) < 1e-3 and 0 <= round(i) < 372 and s[3] == 0, s; return B[round(i)]
            V = {'t7': [float(x) for x in bone], 't6': wt, 'pos': [rnd.uniform(-9, 9) for i in range(3)] + [1.], 'c392': [rnd.uniform(-9, 9) for i in range(4)]}
            a, n0 = run(q[0], q[1], V, two, tex, 99, None); b, n1 = run(W, N, V, two, tex, end, None); c, n2 = run(W, N, V, two | 2, None, end, B)
            for r in ('a', 'b', 'c', 'pos'):
                k = M[r]
                for i in range(4): assert abs(a[k][i] - b[k][i]) < 1e-6 * (1 + abs(a[k][i])) * 50 and abs(a[k][i] - c[k][i]) < 1e-6 * (1 + abs(a[k][i])) * 50, ('%x' % ad, r, a[k], b[k], c[k])
            cnt.add((two, n0, n1, n2))
        ok += 1
    print(ok, 'Programme rechnen gleich; Schritte (zwei Gewichte?, Original, neu mit Textur, neu mit Konstanten):', sorted(cnt))
