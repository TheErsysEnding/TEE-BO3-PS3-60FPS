"""sleeppc.py profile thread fn: raw program counters, link registers and stack of the samples in which the thread sleeps below fn"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k, t, fn = A[0], A[1], int(A[2], 16); J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26).astype(np.int64); i = J['threads'].index(t); us = J['frame_ms'] / len(R); C = collections.Counter()
for r in R[:, 4 + 26 * i:30 + 26 * i]:
    if int(r[0]) >> 31 and fn in [prof.fstart(int(x)) for x in r[2:26] if 0x10000 <= x < 0xdd0000]: C[tuple('%x' % (int(x) & 0x7fffffff if j == 0 else int(x)) for j, x in enumerate(r[:9]))] += 1
for c, n in C.most_common(12): print('%.3f ms  %s' % (n * us, ' '.join(c)))
