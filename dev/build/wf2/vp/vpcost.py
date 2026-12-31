"""vpcost.py: what do the corners of the figures and models really cost? Test programs made out of the programs of the running map (picture wrong while they are on, nothing else changes):
  p16       old program + 16 more instructions (before the end of each way)        -> cost per instruction
  nout      same instructions, only the position is put out (no TEX/COL/FOG)       -> cost per output
  nin       same instructions, only position (figures: also weights, bones) read   -> cost per attribute fetched
  noutin    both
  nA0       same instructions, bones read without address register                 -> cost of the indexed constants
  voll      the new shorter programs (as version 3 of vplive.py)
  vpcost.py make [recording]   PC: -> live/cost.pkl
  vpcost.py test [recording]   PC: checks the programs and the switch code
  vpcost.py list|cmd           PC
  vpcost.py load|out           console (first: vplive.py out)
Runs for the console (every variant against sprung = the old programs behind the same jumps):
  python build/wf2/vp/vpcost.py make frame2 ; python build/wf2/vp/vplive.py out ; python build/wf2/vp/vpcost.py load
  python build/wf2/mem/stepts.py 0 3 <what vpcost.py cmd prints>              full window
  python build/wf2/mem/stepts.py 0 3 <what vpcost.py cmd klein prints>        step 15 in a window of 8x8 pixels: only the work on the corners
  python build/wf2/vp/vpcost.py out"""
import sys, os, struct; A = sys.argv[1:]; sys.argv = ['x']; os.environ['VPPKL'] = 'cost.pkl'; sys.path.insert(0, '@BO3@/build/wf2/vp')
import vplive as V; from vplib import parse_block; from vpx import decode, assemble, encode
def rows(P, O, C, mask):
    """a program list in the form of the game: groups of 8 instructions, masks, constants, end"""
    W = [0x81e9c, 0, 0]
    for k in range(0, len(P), 8): g = P[k:k + 8]; W += [len(g) * 4 << 18 | 0xb80] + [x for q in g for x in q]
    W += [0x41ff0, mask, 0x41ef8, 0x20ffff]; ks = sorted(C); i = 0
    while i < len(ks):
        j = i
        while j + 1 < len(ks) and ks[j + 1] == ks[j] + 1 and ks[j + 1] - ks[i] < 7 * 4: j += 1
        assert ks[i] % 4 == 0; n = (j - i + 4) // 4 * 4; W += [(n + 1) << 18 | 0x1efc, ks[i] // 4] + [C.get(ks[i] + q, 0) for q in range(n)]; i = j + 1
    return tuple(W + [0x20000])
def ends(P): return [i for i, w in enumerate(P) if w[3] & 1]
def fig(P): return any(w[3] & 2 for w in P)                   # indexed constants: figure with bones
def p16(P):
    e = ends(P); Q = []
    for i, w in enumerate(P):
        if i in e:
            rd = decode(w); used = {q.r for q in rd.src if q and q.t == 'R'}; reg = next(x for x in range(1, 48) if x not in used); Q += [tuple(encode(assemble('MAD R%d.xyzw, R%d, R%d, R%d' % (reg, reg, reg, reg)), 0))] * 16
        Q.append(tuple(w))
    # targets: every inserted block in front of the target moves it
    out = []
    for w in Q:
        d = decode(w)
        if d.target is not None:
            t = d.target; n = t + 16 * sum(1 for x in e if x <= t); w = (w[0], w[1], w[2] & ~63 | n >> 3, w[3] & 0x1fffffff | (n & 7) << 29)
        out.append(tuple(w))
    return out
def nout(P):
    Q = []
    for w in P:
        o = w[3] >> 2 & 31
        if o not in (0, 31):
            w = list(w)
            if w[0] >> 30 & 1:
                w[0] &= ~(1 << 30)
                if (w[0] >> 15 & 63) == 63: w[3] &= ~(15 << 13)
            elif (w[3] >> 7 & 63) == 63: w[3] &= ~(15 << 17)
            w[3] |= 31 << 2
        Q.append(tuple(w))
    return Q
def nin(P, f):
    keep = (0, 14, 15) if f else (0,); Q = []
    for w in P:
        if (w[1] >> 8 & 15) not in keep: w = (w[0], w[1] & ~(15 << 8), w[2], w[3])
        Q.append(tuple(w))
    return Q
def nA0(P): return [(w[0], w[1], w[2], w[3] & ~2) for w in P]
def variant(P, O, C, f, form):
    m = next(v for a, v in O if a == 0x1ff0); k = (0, 14, 15) if f else (0,); mk = m & sum(1 << x for x in k)
    if form == 'p16': return rows(p16(P), O, C, m), len(P) + 16 * len(ends(P))
    if form == 'nout': return rows(nout(P), O, C, m), len(P)
    if form == 'nin': return rows(nin(P, f), O, C, mk), len(P)
    if form == 'noutin': return rows(nin(nout(P), f), O, C, mk), len(P)
    if form == 'nA0': return rows(nA0(P), O, C, m), len(P)
FORMS = ['p16', 'nout', 'nin', 'noutin', 'nA0', 'voll']
def steps(rec):
    """programs per step in the recording"""
    from vplib import Mem, frame; m = Mem().cmd('@BO3@/logs/snap/%s/frame.cmd' % rec); S = {}
    for d in frame(m):
        if d.kind == 'idx' and d.batches: S.setdefault(d.step, {}); S[d.step][d.vp] = S[d.step].get(d.vp, 0) + d.n
    return S
def other(R, P, form):
    from simall import convert
    if form == 'voll': N = convert(R, 'full'); return {a: v for a, v in N.items() if a in USE}
    N = {}
    for a in USE:
        if a not in P: continue
        p, C, O, n = P[a]
        if not any(x == 0x1ff0 for x, v in O): continue
        w, k = variant(p, O, C, fig(p), form); q = parse_block(lambda i: w[i // 4], 0); assert len(q[0]) == k and ends(q[0]) and dict(q[1]) == dict(C), (hex(a), form); N[a] = (2 if fig(p) else 1, k, list(w))
    return N
USE = set()
if __name__ == '__main__' and A:
    c = A[0]; rec = A[1] if len(A) > 1 else 'frame2'
    if c in ('make', 'test'):
        S = steps(rec); USE = {a for s in (8, 9, 11, 12, 14, 15, 16, 17, 18, 19) for a in S.get(s, {})}; print('programs per step:', {s: len(S[s]) for s in sorted(S)})
        if c == 'make': V.make(rec, FORMS, other, USE)
        else: V.test(rec)
    elif c == 'cmd':
        k = len(A) > 1 and A[1].startswith('klein'); nm = ['sprung'] + FORMS; o = []
        for n in nm:
            t = V.cmd(n); o.append('"%s%s=%s"' % ('k_' if k else '', n, ('clip 15 8 8,' if k else 'clip 0 0 0,') + t))
        if k: o = ['"sprung=clip 0 0 0,%s"' % V.cmd('sprung')] + o
        print(' '.join(o))
    elif c == 'list':
        J = V.get()
        for a, q in J['info'].items(): print('%x %3d -> %s' % (a, q[-1], ' '.join('%s %s' % (f, x[1] if x else '-') for f, x in zip(J['forms'], q))))
    else: sys.argv = ['vplive.py', c]; A2 = [c]; import runpy; os.environ['VPPKL'] = 'cost.pkl'; sys.argv = ['vplive.py'] + A; runpy.run_path('@BO3@/build/wf2/vp/vplive.py', run_name='__main__')
