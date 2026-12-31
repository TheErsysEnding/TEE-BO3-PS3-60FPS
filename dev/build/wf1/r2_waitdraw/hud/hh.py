import pickle, sys
def join(L):
    L = sorted(L); o = []
    for a, b in L:
        if o and a <= o[-1][1]: o[-1][1] = max(o[-1][1], b)
        else: o.append([a, b])
    return o
def meet(A, B):
    i = j = 0; o = []
    while i < len(A) and j < len(B):
        a = max(A[i][0], B[j][0]); b = min(A[i][1], B[j][1])
        if a < b: o.append((a, b))
        if A[i][1] < B[j][1]: i += 1
        else: j += 1
    return o
for sn in ('fire', 'r20c'):
    SEG, sp = pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/out/hud_%s.pkl' % sn, 'rb')); P = {}
    for n, r, w in SEG: q = P.setdefault(n, [[], []]); q[0] += r; q[1] += w
    P = {n: [join(x) for x in P[n]] for n in P}
    for a, b in (('HUD events', 'HUD layout'), ('HUD events', 'HUD render'), ('Draw2D', 'HUD events'), ('main', 'HUD events')):
        for t, x, y in (('W/R', 1, 0), ('R/W', 0, 1), ('W/W', 1, 1)): print(sn, a, b, t, ['%x..%x' % q for q in meet(P[a][x], P[b][y]) if not sp - 0x20000 <= q[0] < sp + 0x1000][:10])
