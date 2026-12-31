"""pb3.py: third test bench of the agent post: the time of every BEGINNING of a program (its first k instructions, a fence, then the same filler): the steps between them show which instruction
starts a new pass and what each pass really costs.  Paused horde scene, version 19, parts fixp / cube off (like pb.py).
  python build/wf2/post/pb3.py run [rounds]       about 50 s; result build/wf2/post/res/prefix.json
  python build/wf2/post/pb3.py list               offline
  python build/wf2/post/pb3.py show               offline: table from the result, next to the model"""
import sys, struct, json, os; AR = sys.argv[1:]; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import pb, pbsets; from pbsets import FX, CC, LEN; from fx import asm, words, text
H = pb.H; FILL = 'MAD.X H0, H0, H0, H0'
def forms():
    import pickle; F = pbsets.FXS(); C = pbsets.CCS(); f = lambda a, n: text(pbsets.orig(a, n))
    return {FX: [('original', f(FX, 880)), ('FX13 new', text(asm(F['FX13 new']) if isinstance(F['FX13 new'], str) else F['FX13 new'])), ('FX13 order 6', text(asm(F['FX13 order 6']) if isinstance(F['FX13 order 6'], str) else F['FX13 order 6']))],
            CC: [('original', f(CC, 448)), ('CC8 new', text(asm(C['CC8 new']) if isinstance(C['CC8 new'], str) else C['CC8 new'])), ('CC8 order 11', text(asm(C['CC8 order 11']) if isinstance(C['CC8 order 11'], str) else C['CC8 order 11']))]}
def variants():
    """{place: [(program, k, filler, bytes)]}"""
    o = {}
    for a, L in forms().items():
        o[a] = []; nf = {FX: 16, CC: 12}[a]
        for m in (6, 8, 10, 12, 14, 16, 20, 24): o[a].append(('filler', 0, m, asm(['MOV.X H0, f[%s]' % {FX: 'TEX1', CC: 'TEX0'}[a], 'FENCT -, '] + [FILL] * m)))
        for n, t in L:
            K = len(t); big = 0
            for k in range(1, K + 1):
                for m in (nf, 0):
                    try: b = asm(t[:k] + ((['FENCT -, '] + [FILL] * m) if m else []))
                    except Exception as e: raise Exception('%s %d: %s' % (n, k, e))
                    if len(b) > LEN[a]: continue
                    if m == 0 and k < K - 5 and len(asm(t[:k] + ['FENCT -, '] + [FILL] * nf)) <= LEN[a]: continue       # without filler only near the end (and where the filler does not fit)
                    o[a].append((n, k, m, b))
    return o
def make(rev=0):
    o = variants(); N = max(len(v) for v in o.values()); V = []
    for i in range(N): V.append((str(i), [(a, v[i][3].ljust(LEN[a], b'\0')) for a, v in o.items() if i < len(v)]))
    return o, V
if __name__ == '__main__' and AR[0] in ('list', 'run'):
    o, V = make()
    for a, v in o.items(): print('%x: %d variants, largest %d bytes' % (a, len(v), max(len(x[3]) for x in v)))
    PART = 60; print(len(V), 'measurements in', (len(V) + PART - 1) // PART, 'loads')
    for j in range(0, len(V), PART): q, y = pb.blocks(pb.make([], V[j:j + PART]), 7744); print('   load', len(q), 'bytes')
    if AR[0] == 'run':
        RN = int(AR[1]) if len(AR) > 1 else 2; B = pb.Bench(); R = {}
        try:
            for j in range(0, len(V), PART):
                Q = pb.make([], V[j:j + PART]); B.go(Q)
                for r in range(RN):
                    N = list(range(len(Q))) if r % 2 == 0 else list(range(len(Q)))[::-1]
                    for i, (p, st) in zip(N, B.measure(N, 130, (12, 14, 15), 8)):
                        z = pb.three(p, st)
                        for a, v in o.items():
                            if z.get(a) is None: continue
                            n = ('real', -1, 0) if i == 0 else v[j + i - 1][:3] if j + i - 1 < len(v) else None
                            if n: R.setdefault('%x' % a, {}).setdefault('%s/%d/%d' % n, []).append(z[a])
            os.makedirs(H + 'res', exist_ok=True); json.dump(R, open(H + 'res/prefix.json', 'w', newline='\n')); print('res/prefix.json:', {a: len(v) for a, v in R.items()})
        finally: B.close()
if __name__ == '__main__' and AR[0] in ('run', 'show'):
    import cyc; from compact import short; R = json.load(open(H + 'res/prefix.json')); med = pb.med; F = forms()
    for a, v in R.items():
        A = int(a, 16); g = lambda n: med(v[n]) / .0576 if n in v else None; print('== place %s   filler:' % a, '  '.join('%s: %.2f' % (k.split('/')[2], g(k)) for k in v if k.startswith('filler')), '  real program %.2f' % g('real/-1/0'))
        for n, t in F[A]:
            nf = {FX: 16, CC: 12}[A]; last = None; print('--', n)
            for k in range(1, len(t) + 1):
                x, y = g('%s/%d/%d' % (n, k, nf)), g('%s/%d/0' % (n, k)); L = cyc.dec(asm(t[:k]), (1,) if A == CC else ()); d = '' if x is None or last is None else '%+6.2f' % (x - last); last = x if x is not None else last
                print('   %2d  %-60s with filler %s %6s  alone %s   model %d' % (k, short(t[k - 1])[:60], '%6.2f' % x if x is not None else '  -   ', d, '%6.2f' % y if y is not None else '  -   ', cyc.cost(L)))
