"""callers2.py name thread fnlist [levels]: samples where one of fns is in the chain (the outermost one counts): ms by the chain of callers above"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
FN = [int(x, 16) for x in a[2].split(',')]; lev = int(a[3]) if len(a) > 3 else 5
for tn in a[1].split(','):
    name = a[0]; J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(tn); pw = J.get('words', 14); R = prof.load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); n = len(T); k = J['frame_ms'] / n
    wt = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; C = collections.Counter(); F = collections.Counter()
    for row, w in zip(T, wt):
        c = prof.chain(row); js = [j for j, f in enumerate(c) if f in FN]
        if not js: continue
        j = js[-1]; F[c[j]] += 1; C[(c[j],) + tuple(c[j + 1:j + 1 + lev])] += 1
    print('%s %s: %.2f ms with %s' % (name, tn, sum(F.values()) * k, ' '.join('%x %.2f' % (f, v * k) for f, v in F.most_common())))
    for c, v in C.most_common(28): print('  %.3f  %s' % (v * k, ' < '.join('%x' % x for x in c)))
