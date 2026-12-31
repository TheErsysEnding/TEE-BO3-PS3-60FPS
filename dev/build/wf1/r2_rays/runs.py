"""runs.py name thread fn [fn..]: how often a function is entered per picture and how long one stay is (runs of neighbouring samples with fn in the chain)"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
name, tn = a[0], a[1]; J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(tn); pw = J.get('words', 14); R = prof.load(name, nt, pw)
t = R[:, 0].astype(np.int64); d = np.diff(t) & 0xffffffff; tt = np.concatenate([[0], np.cumsum(d)]) / 79.8 / 1000; ms = J['frame_ms']; print('samples', len(R), 'spacing %.3f ms (median %.3f)' % (np.mean(d) / 79800, np.median(d) / 79800), 'total %.1f ms = %.1f pictures' % (tt[-1], tt[-1] / ms))
T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); T[:, 0] &= 0x7fffffff; ch = [prof.chain(r) for r in T]
for f in a[2:]:
    f = int(f, 16); k = [i for i, c in enumerate(ch) if f in c]; runs = []
    for i in k:
        if runs and tt[i] - tt[runs[-1][1]] < 1.2: runs[-1][1] = i; runs[-1][2] += 1
        else: runs.append([i, i, 1])
    L = np.array([tt[e] - tt[s] for s, e, n in runs]) if runs else np.zeros(1)
    print('%x: %d samples (%.3f ms per picture), %d runs = %.2f per picture, samples per run %.1f, length mean %.2f median %.2f max %.2f ms' % (f, len(k), len(k) * ms / len(R), len(runs), len(runs) / (tt[-1] / ms), len(k) / max(1, len(runs)), L.mean(), np.median(L), L.max()))
