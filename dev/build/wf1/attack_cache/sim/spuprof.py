"""spuprof.py phys|coll [n]: hot functions of a translated SPE program: cycles, instructions, stalls; functions = targets of brsl"""
import sys, bisect, collections; from sl import load
k = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 30; T = load({'phys': 'nuge_physics', 'coll': 'nuge_collision', 'ofl': 'entity_offload_spu'}[k])
L = [l.split() for l in open('@BO3@/build/wf1/attack_cache/sim/prof_%s.txt' % k)]; h = L[0]; P = {int(a, 16): (int(c), int(i)) for a, c, i in L[1:]}
S = sorted({int(x[1].split(',')[-1], 16) for x in T.values() if x[0] == 'brsl' and '0x' in x[1]} | {0x4000}); f = lambda a: S[bisect.bisect_right(S, a) - 1]
tot = sum(c for c, i in P.values()); print('cycles %s instructions %s taken branches %s without a hint %s (%.0f %% of the cycles)' % (h[1], h[2], h[3], h[4], 1800 * int(h[4]) / int(h[1])))
C = collections.Counter(); I = collections.Counter(); W = collections.Counter(); N = {}
for a, (c, i) in P.items():
    F = f(a); C[F] += c; I[F] += i; W[F] += i if T[a][0] in ('nop', 'lnop') else 0; N[F] = max(N.get(F, 0), i if a == F else 0)
for F, c in C.most_common(n): print('%6x %9d cycles %5.1f %%  %8d instructions (%d nops)  CPI %.2f  calls %d  size %d' % (F, c, 100 * c / tot, I[F], W[F], c / I[F], P.get(F, (0, 0))[1], (S + [0x40000])[bisect.bisect_right(S, F)] - F))
