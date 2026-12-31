"""waitret.py profile thread fn [top]: samples inside of function fn (job waiting for example) grouped by the RETURN ADDRESSES of the callers above it (not only by function): which call exactly waits, asleep and awake"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k, t, fn = A[0], A[1], int(A[2], 16); top = int(A[3]) if len(A) > 3 else 25; J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26).astype(np.int64); i = J['threads'].index(t); us = J['frame_ms'] / len(R); C = collections.defaultdict(lambda: [0, 0])
for r in R[:, 4 + 26 * i:4 + 26 * i + 26]:
    c = [int(x) for x in r[2:26] if 0x10000 <= x < 0xdd0000]; f = [prof.fstart(x) for x in c]
    if fn in f:
        j = max(q for q, x in enumerate(f) if x == fn); key = tuple('%x' % x for x in c[j + 1:j + 4]); C[key][int(r[0]) >> 31 & 1] += 1
for key, v in sorted(C.items(), key=lambda x: -sum(x[1]))[:top]: print('%5.2f ms (asleep %.2f)  %s' % (sum(v) * us, v[1] * us, ' < '.join('%s(%x)' % (x, prof.fstart(int(x, 16))) for x in key)))
