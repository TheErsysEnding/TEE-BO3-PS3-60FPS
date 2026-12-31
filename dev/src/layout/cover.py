"""cover.py map.json ... : how much of the recorded time lies in the copied code, and on how many lines / pages the recorded instructions lie before and after (per thread, recordings k1 and k0)"""
import sys, os, json; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm18l'
import numpy as np, prof
S = {}
for k in ('k1', 'k0'):
    J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26)
    for i, t in enumerate(J['threads']): T = R[:, 4 + 26 * i].astype(np.int64); S.setdefault(t, []).append(T[(T >= 0x10200) & (T < 0xa39a34)])
for p in A:
    M = np.array(sorted([int(q[2], 16), int(q[1], 16) - int(q[0], 16), int(q[0], 16)] for q in json.load(open(p))['map'])); print(p.split('/')[-1])
    for t in ('main', 'server', 'helper', 'draw', 'sound'):
        T = np.concatenate(S[t]); i = np.clip(np.searchsorted(M[:, 0], T, 'right') - 1, 0, None); ok = (T >= M[i, 0]) & (T < M[i, 0] + M[i, 1]); N = np.where(ok, T - M[i, 0] + M[i, 2], T)
        def need(x, sh):
            u, c = np.unique(x >> sh, return_counts=True); c = np.sort(c)[::-1]; s = np.cumsum(c); return int(np.searchsorted(s, s[-1] * .9)) + 1, len(u)
        print('  %-7s in der Kopie %5.1f %% der Zeit; Zeilen fuer 90 %% / alle: %5d /%5d -> %5d /%5d;  Seiten zu 4 KB: %4d /%4d -> %4d /%4d' % ((t, 100 * ok.mean()) + need(T, 7) + need(N, 7) + need(T, 12) + need(N, 12)))
