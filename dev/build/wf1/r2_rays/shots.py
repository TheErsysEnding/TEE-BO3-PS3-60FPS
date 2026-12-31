"""shots.py name thread top inner: the chains (functions) between <top> and <inner>, with ms per picture; and how many samples in a row belong to one shot"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
name, tn, top, inn = a[0], a[1], int(a[2], 16), int(a[3], 16)
J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(tn); pw = J.get('words', 14); R = prof.load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); n = len(T); k = J['frame_ms'] / n
T[:, 0] &= 0x7fffffff; C = collections.Counter(); O = collections.Counter(); tot = 0
for row in T:
    c = prof.chain(row)
    if top in c:
        tot += 1; j = c.index(top); s = c[:j + 1]
        if inn in s: C[tuple(s[s.index(inn):])] += 1
        else: O[tuple(s[-4:])] += 1
print(name, tn, 'below %x: %.3f ms per picture' % (top, tot * k))
for c, v in C.most_common(14): print('  %.3f' % (v * k), ' <- '.join(prof.nm(x) for x in c))
print(' without %x:' % inn)
for c, v in O.most_common(16): print('  %.3f' % (v * k), ' <- '.join(prof.nm(x) for x in c))
