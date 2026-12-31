"""segs.py file: common bytes of phase 0 (in between) and phases 1/2 (moved block)"""
import sys, pickle, collections
SEG, sp = pickle.load(open(sys.argv[1], 'rb')); show = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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
P = {0: {}, 1: {}, 2: {}}
for p, n, r, w in SEG: q = P[p].setdefault(n, [[], []]); q[0] += r; q[1] += w
for p in P:
    for n in P[p]: P[p][n] = [join(x) for x in P[p][n]]
def queue(a): return 0xe46400 <= a < 0xe46900 or 0x38f38000 <= a < 0x38f80000 or 0x41000000 <= a < 0x41140000 or sp - 0x8000 <= a < sp + 0x40
for title, x, y in (('written in between, READ by the moved block', 1, 0), ('read in between, WRITTEN by the moved block', 0, 1), ('written by both', 1, 1)):
    print('=====', title)
    for a in P[0]:
        for p in (1, 2):
            for b in P[p]:
                L = [q for q in meet(P[0][a][x], P[p][b][y]) if not queue(q[0])]
                if L: print('  %-22s | %d %-22s %6d bytes in %4d pieces: %s' % (a, p, b, sum(v - u for u, v in L), len(L), ' '.join('%x..%x' % q for q in L[:show])))
