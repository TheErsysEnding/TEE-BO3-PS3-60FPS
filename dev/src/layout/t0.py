"""Time of one simple integer instruction and of a function's first instruction in code that runs exactly once per picture (uses the block sets of coldline.py)"""
import io, contextlib, sys; sys.path.insert(0, "@BO3@/src"); sys.path.insert(0, "@BO3@/src/layout"); import prof
with contextlib.redirect_stdout(io.StringIO()): from coldline import *
simple = lambda w: (w >> 26) in (14, 15, 24, 28, 20, 21) or (w >> 26 == 31 and (w >> 1 & 0x3ff) in (266, 40, 444, 28, 24, 536, 922, 954, 986))
for t, roots in (('main', (0x5b5160, 0x16dee0, 0x41d668, 0xd1e70, 0x1e4de4)),):
    D = tree(roots); P = []; E = []; SV = []
    for fi, M in D.items():
        for b in M:
            A = range(int(st[b]), int(en[b]), 4)
            if int(st[b]) == int(ent[fi]): E.append(int(st[b]))
            for j, a in enumerate(A):
                w = G.w(a)
                if j and a & 127 and w >> 26 in (15, 24) : P.append(a)              # lis / ori: never wait for anything
                if w >> 26 == 62 and (w >> 16 & 31) == 1 and not w & 3 and a & 127 and j: SV.append(a)          # std to the stack
    for k in ('k1', 'k0'):
        J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R) * 1000; i = J['threads'].index(t); T = R[:, 4 + 26 * i].astype(np.int64); u, c = np.unique(T, return_counts=True); C = dict(zip(u.tolist(), c.tolist()))
        f = lambda L: 1000 * sum(C.get(a, 0) for a in L) * us / max(1, len(L))
        print(k, t, 'lis/ori %.1f ns (%d Stellen, %d Stichproben)  std auf den Stapel %.1f ns (%d)  erster Befehl einer Funktion %.0f ns (%d Stellen, %d Stichproben)' % (f(P), len(P), sum(C.get(a, 0) for a in P), f(SV), len(SV), f(E), len(E), sum(C.get(a, 0) for a in E)))
