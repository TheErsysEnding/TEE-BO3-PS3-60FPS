"""Where does a thread sleep? sleepers.py profile thread [depth] [from] : callers of the sleeping samples"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import prof, numpy as np
NAME, TN = A[0], A[1]; DEP = int(A[2]) if len(A) > 2 else 8
J = json.load(open(prof.D + NAME + '.prj')); nt = len(J['threads']); th = J['threads'].index(TN); per = J.get('words', 14); R = prof.load(NAME, nt, per); T = R[:, 4 + per * th:4 + per * th + per].astype(np.int64); k = J['frame_ms'] / len(T); w = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; C = collections.Counter()
for row, z in zip(T, w):
    if z: C[' < '.join('%x' % f for f in prof.chain(row)[:DEP])] += 1
print('%s schlaeft %.2f von %.2f ms' % (TN, w.sum() * k, J['frame_ms']))
for x, n in C.most_common(16): print('%6.3f ms  %s' % (n * k, x))
