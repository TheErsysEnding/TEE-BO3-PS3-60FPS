"""Who calls the function in the samples: parents.py profile thread fn [depth]"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import prof, numpy as np
NAME, TN, FN = A[0], A[1], int(A[2], 16); DEP = int(A[3]) if len(A) > 3 else 3
J = json.load(open(prof.D + NAME + '.prj')); nt = len(J['threads']); th = J['threads'].index(TN); per = J.get('words', 14); R = prof.load(NAME, nt, per); T = R[:, 4 + per * th:4 + per * th + per].astype(np.int64); k = J['frame_ms'] / len(T); w = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; C = collections.Counter(); S = collections.Counter()
for row, z in zip(T, w):
    if z: continue
    c = prof.chain(row)
    if FN in c: i = c.index(FN); C[' < '.join('%x' % f for f in c[i:i + 1 + DEP])] += 1; S[int(row[0]) if i == 0 else 0] += 1
for x, n in C.most_common(14): print('%6.3f ms  %s' % (n * k, x))
