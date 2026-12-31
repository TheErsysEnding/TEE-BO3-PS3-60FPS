"""numtest.py: the original programs and the new forms (forms13.py) on random and extreme inputs: every instruction calculated with numpy in 32 / 16 bit (rounding to nearest and, second run, towards zero).
Texture reads give the numbers of the test: for the edge smoothing the five corner / centre colours are random, the four offset reads a smooth function of their coordinates (so wrong coordinates are seen)."""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import numpy as np, ir, pbsets, forms13; from fx import asm, words, OP, SW
np.seterr(all='ignore'); f32 = np.float32
def h16(x, trunc):
    """32 bit -> 16 bit number and back"""
    if not trunc: return x.astype(np.float16).astype(f32)
    y = x.astype(np.float16); big = np.abs(y.astype(f32)) > np.abs(x); z = np.where(big & np.isfinite(x), np.nextafter(y, np.float16(0)), y); return z.astype(f32)
def run(P, inp, tex, n, trunc=0, half_out=True):
    """P = list of ir.I; inp[attr] = array (n, 4); tex(unit, coordinate array) -> (n, 4)"""
    R = np.zeros((48, 4, n), f32); H = np.zeros((96, 4, n), f32); CC = np.zeros((4, n), f32)      # both views are kept in step: H(2k) = R(k).xy, but as numbers only valid in the view written last (ir.sem has proved that)
    for i in P:
        S = []
        for q, (t, r, h, sw, ng, ab, md) in enumerate(i.src):
            v = (H[r] if h else R[r]) if t == 0 else inp[i.attr].T if t == 1 else np.array([struct.unpack('>f', struct.pack('>I', SW(x)))[0] for x in struct.unpack('>4I', i.k)], f32)[:, None] * np.ones((1, n), f32)
            v = v[list(sw)]
            if ab: v = np.abs(v)
            if ng: v = -v
            if md == 5: v = np.clip(np.floor(v * 1024) / 1024, -2, 2 - 1 / 1024).astype(f32)
            S.append(v)
        o = OP[i.op]; a = S[0] if S else None; b = S[1] if len(S) > 1 else None; c = S[2] if len(S) > 2 else None; D = np.float64
        if o == 'MOV': y = a
        elif o == 'MUL': y = a.astype(D) * b
        elif o == 'ADD': y = a.astype(D) + b
        elif o == 'MAD': y = a.astype(D) * b + c
        elif o == 'LRP': y = a.astype(D) * b + (1 - a.astype(D)) * c
        elif o == 'MIN': y = np.minimum(a, b)
        elif o == 'MAX': y = np.maximum(a, b)
        elif o in ('SLT', 'SGT', 'SGE', 'SLE', 'SEQ', 'SNE'): y = {'SLT': a < b, 'SGT': a > b, 'SGE': a >= b, 'SLE': a <= b, 'SEQ': a == b, 'SNE': a != b}[o].astype(f32)
        elif o == 'FLR': y = np.floor(a)
        elif o == 'FRC': y = a - np.floor(a)
        elif o == 'DP2': y = np.repeat((a[:2].astype(D) * b[:2]).sum(0)[None], 4, 0)
        elif o == 'DP2A': y = np.repeat(((a[:2].astype(D) * b[:2]).sum(0) + c[0])[None], 4, 0)
        elif o == 'DP3': y = np.repeat((a[:3].astype(D) * b[:3]).sum(0)[None], 4, 0)
        elif o == 'EX2': y = np.repeat(np.exp2(a[0].astype(D))[None], 4, 0)
        elif o == 'DIV': y = a.astype(D) / b[0]
        elif o == 'DIVSQ': y = np.where(a == 0, 0, a.astype(D) / np.sqrt(np.abs(b[0]).astype(D)))
        elif o in ('TEX', 'TXL'): y = tex(i.tex, a)
        else: raise ValueError(o)
        y = np.nan_to_num(y.astype(f32), nan=0., posinf=3e38, neginf=-3e38) if o in ('DIV', 'DIVSQ') else y.astype(f32); y = y * {0: 1, 1: 2, 2: 4, 3: 8, 5: .5, 6: .25, 7: .125}[i.sc]
        if i.pr == 1 or (i.half and not i.none): y = h16(y, trunc)
        if i.sat: y = np.clip(y, 0, 1)
        if i.half and not i.none and i.pr != 1: y = h16(y, trunc)
        k = np.ones((4, n), bool)
        if i.cond != 7: z = CC[list(i.cs)]; k = {1: z < 0, 2: z == 0, 3: z <= 0, 4: z > 0, 5: z != 0, 6: z >= 0, 0: z != z}[i.cond]
        for m in i.mask:
            if i.cc: CC[m] = np.where(k[m], y[m], CC[m])
            if not i.none: T = H if i.half else R; T[i.dst, m] = np.where(k[m], y[m], T[i.dst, m])
    return H[0].copy() if half_out else R[0].copy()
def edge(n, R, mode):
    """inputs of the edge smoothing"""
    q = lambda *s: R.integers(0, 256, s).astype(f32) / f32(255); inp = {ir_attr: None for ir_attr in ()}; from fx import IN; A = {x: IN.index(x) for x in ('TEX0', 'TEX1', 'TEX2', 'TEX3')}; xy = R.random((n, 2)).astype(f32); d = np.array([.5 / 960, .5 / 720], f32)
    inp = {A['TEX0']: np.concatenate([xy - d, xy + d], 1).astype(f32), A['TEX1']: np.concatenate([xy, xy * 0], 1).astype(f32), A['TEX2']: np.tile(np.array([0, 0, pbsets.A_, pbsets.B_], f32), (n, 1)), A['TEX3']: np.tile(np.array([0, 0, pbsets.C_, pbsets.D_], f32), (n, 1))}
    base = q(4, n); near = np.clip(base[3] + (R.random((5, n)) - .5) * {0: 2, 1: .3, 2: .05, 3: 0}[mode], 0, 1).astype(f32); lum = np.round(near * 255).astype(f32) / f32(255) if R.random() < .7 else near; col = q(5, 3, n); grad = (R.random((4, 2, n)) - .5) * 200
    def tex(u, c):
        rel = [(c[0] - xy[:, 0]) * 960, (c[1] - xy[:, 1]) * 720]; corner = (np.abs(np.abs(rel[0]) - .5) < 2e-2) & (np.abs(np.abs(rel[1]) - .5) < 2e-2); centre = (np.abs(rel[0]) < 1e-3) & (np.abs(rel[1]) < 1e-3)
        return rel, corner, centre
    st = {'i': 0}
    def make():
        cnt = [0]
        def t(u, c):
            rel, corner, centre = tex(u, c); o = np.zeros((4, n), f32); k = cnt[0]; cnt[0] += 1
            if corner.mean() > .99: j = (np.median(rel[0]) > 0) * 1 + (np.median(rel[1]) > 0) * 2; o[3] = lum[j]; o[:3] = col[j]; return o
            if centre.mean() > .999: o[:3] = col[4]; o[3] = lum[4]; return o
            x = np.clip(np.nan_to_num(rel[0], nan=0., posinf=1e4, neginf=-1e4), -9, 9); z = np.clip(np.nan_to_num(rel[1], nan=0., posinf=1e4, neginf=-1e4), -9, 9)
            for j in range(4): o[j] = np.clip((lum[4] if j == 3 else col[4][j]) + grad[j, 0] * x * .004 + grad[j, 1] * z * .004, 0, 1)
            return o
        return t
    return inp, make
if __name__ == '__main__':
    R = np.random.default_rng(5); o = pbsets.orig(pbsets.FX, 880); A = ir.load(o[:words(o)[1]]); B = ir.load(asm(forms13.FX13)); tot = 0; bad = 0; skip = 0; far = 0
    for trunc in (0, 1):
        for rnd in range(24):
            n = 100000; inp, make = edge(n, R, rnd % 4); a = run(A, inp, make(), n, trunc); b = run(B, inp, make(), n, trunc); d = np.abs(np.round(a * 255) - np.round(b * 255)).max(0); e = np.abs(a - b).max(0); tot += n; bad += int((d > 0).sum()); far += int((e > 0).sum())
        print('edge smoothing, %s: %d tests so far, %d with another 8 bit result, %d with any difference' % ('rounding to nearest' if not trunc else 'towards zero', tot, bad, far))
    from fx import IN; cc0 = pbsets.orig(pbsets.CC, 448); P = {'CC8': (ir.load(cc0[:words(cc0)[1]]), ir.load(asm(forms13.CC8)))}
    import pm; cn = pm.M('frame1', None).rd(0xc31dcd00, 352); P['CN8'] = (ir.load(cn[:words(cn)[1]]), ir.load(asm(forms13.CN8)))
    for nm, (A, B) in P.items():
        n = 400000; q = R.integers(0, 256, (2, 4, n)).astype(f32) / f32(255); q[1] = q[1] * (R.random(n) < .5); T0 = IN.index('TEX0'); inp = {T0: np.zeros((n, 4), f32)}
        def tx(u, c): return q[0] if u == 0 else q[1] if u == 2 else np.stack([c[0] * .5 + c[1] * .3, c[1] * .7 + c[2] * .1, c[2], c[0]]).astype(f32)
        print(nm, 'different results:', int((run(A, inp, tx, n) != run(B, inp, tx, n)).any(0).sum()), 'of', n)
