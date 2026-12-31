"""longpic.py name: what do the longest pictures do more than the middle ones?  (main thread, samples)"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
name = sys.argv[1]; J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw)
d = np.diff(R[:, 0].astype(np.int64)) & 0xffffffff; big = d > 5 * 79800; d = np.where(big, 45000, d); T = np.concatenate([[0], np.cumsum(d)]) / 79800.0; w = np.concatenate([d, [0]]) / 79800.0
th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); sl = M[:, 0] >> 31 != 0; M[:, 0] &= 0x7fffffff; ch = [prof.chain(r) for r in M]
b = []; seen = False
for i, c in enumerate(ch):
    if 0x41d668 in c: seen = True
    elif seen and 0x16dee0 not in c and 0x1e4de4 not in c: b.append(i); seen = False
L = np.diff(T[b]); n = np.array([sum(0x41d668 in c for c in ch[a:e]) for a, e in zip(b, b[1:])]); med = np.median(L)
ok = (L > .6 * med) & (L < 1.75 * med); print(name, 'pictures', len(L), 'used', ok.sum(), 'median %.2f' % med)
q1, q2 = np.quantile(L[ok], [.25, .75]); lo = ok & (L >= q1) & (L <= q2); hi = ok & (L >= np.quantile(L[ok], .88)); print('middle half %.2f ms (%d pictures), longest eighth %.2f ms (%d)' % (L[lo].mean(), lo.sum(), L[hi].mean(), hi.sum()))
F = collections.defaultdict(lambda: np.zeros(len(L))); S = collections.defaultdict(lambda: np.zeros(len(L))); Z = np.zeros(len(L))
for p, (a, e) in enumerate(zip(b, b[1:])):
    for i in range(a, e):
        for f in set(ch[i]): F[f][p] += w[i]
        S[ch[i][0]][p] += w[i]
        if sl[i]: Z[p] += w[i]
print('asleep: middle %.2f, long %.2f' % (Z[lo].mean(), Z[hi].mean()))
D = sorted(((v[hi].mean() - v[lo].mean(), f) for f, v in F.items()), reverse=True)
print('with everything below (ms more in the long pictures | middle | long):')
for x, f in D[:46]: print('  %+6.2f  %6.2f %6.2f  %s' % (x, F[f][lo].mean(), F[f][hi].mean(), prof.nm(f)))
D = sorted(((v[hi].mean() - v[lo].mean(), f) for f, v in S.items()), reverse=True)
print('own time:')
for x, f in D[:24]: print('  %+6.2f  %6.2f %6.2f  %s' % (x, S[f][lo].mean(), S[f][hi].mean(), prof.nm(f)))
