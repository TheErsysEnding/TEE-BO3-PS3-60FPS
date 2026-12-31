"""split.py name thread outer1,outer2,.. inner1,inner2,..: ms of the innermost-listed functions below each outer function"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
name, tn = a[0], a[1]; O = [int(x, 16) for x in a[2].split(',')]; I = [int(x, 16) for x in a[3].split(',')]
J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(tn); pw = J.get('words', 14); R = prof.load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); n = len(T); k = J['frame_ms'] / n
T[:, 0] &= 0x7fffffff; C = collections.Counter(); H = collections.Counter()
for row in T:
    c = prof.chain(row)
    for o in O:
        if o in c:
            j = c.index(o); H[o] += 1; s = c[:j]
            for i in I:
                if i in s: C[o, i] += 1
print('%-28s' % 'ms per picture' + ''.join('%10x' % o for o in O)); print('%-28s' % 'all' + ''.join('%10.3f' % (H[o] * k) for o in O))
for i in I: print('%-28s' % prof.nm(i)[:28] + ''.join('%10.3f' % (C[o, i] * k) for o in O))
