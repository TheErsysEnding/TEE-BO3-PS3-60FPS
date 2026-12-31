"""perpic.py name [fn ...]: samples cut into pictures (begin = first sample of main inside 5b5160's new round): how long single pictures are and what is long in them"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
name = sys.argv[1]; F = [int(x, 16) for x in sys.argv[2:]] or [0x6753ac, 0xe48d0, 0x16dee0, 0x41d668]
J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); print({k: (v if not isinstance(v, (list, dict)) else str(v)[:120]) for k, v in J.items()}, R.shape)
t = R[:, 0].astype(np.int64); d = np.diff(t) & 0xffffffff; T = np.concatenate([[0], np.cumsum(d)]) / 79800.0          # ms
print('gap of the samples ms: median %.3f, max %.2f, over 0.5 ms %d' % (np.median(d) / 79800.0, d.max() / 79800.0, (d > 40000).sum())); print('columns 1..3:', [(int(R[:, i].min()), int(R[:, i].max()), len(np.unique(R[:, i]))) for i in (1, 2, 3)])
th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); sl = M[:, 0] >> 31 != 0; M[:, 0] &= 0x7fffffff
ch = [prof.chain(r) for r in M]; ins = {f: np.array([f in c for c in ch]) for f in F + [0x16dee0]}
d = np.where(d > 5 * 79800, 45000, d); T = np.concatenate([[0], np.cumsum(d)]) / 79800.0
seen = False; b = []
for i in range(len(ch)):
    c = ch[i]
    if 0x41d668 in c: seen = True
    elif seen and 0x16dee0 not in c and 0x1e4de4 not in c: b.append(i); seen = False
L = np.diff(T[b]); print('pictures', len(L), 'length ms mean %.2f median %.2f; quantiles 5 25 75 90 95 99 max' % (L.mean(), np.median(L)), np.round(np.quantile(L, [.05, .25, .75, .9, .95, .99, 1]), 1))
w = np.concatenate([d, [0]]) / 79800.0
np.save('@BO3@/build/wf1/attack_cache/sim/perpic_%s.npy' % name, np.array(b))
for f in F:
    q = np.array([w[a:e][ins[f][a:e]].sum() for a, e in zip(b, b[1:])]); q2 = np.array([w[a:e][ins[f][a:e] & sl[a:e]].sum() for a, e in zip(b, b[1:])])
    print('%x: ms per picture mean %.2f (asleep %.2f) quantiles 5 25 50 75 90 95 max' % (f, q.mean(), q2.mean()), np.round(np.quantile(q, [.05, .25, .5, .75, .9, .95, 1]), 2), 'correlation with the length %.2f' % np.corrcoef(q, L)[0, 1], '| in the longest tenth %.2f' % q[L >= np.quantile(L, .9)].mean())
