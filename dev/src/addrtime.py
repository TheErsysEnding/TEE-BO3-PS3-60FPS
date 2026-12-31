"""addrtime.py profile thread from to [min us]: time per instruction with disassembly (own code: from the elf), in us per picture"""
import sys, json; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, d, numpy as np
k, t, a, b = A[0], A[1], int(A[2], 16), int(A[3], 16); mn = float(A[4]) if len(A) > 4 else 0
J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); i = J['threads'].index(t); R = prof.load(k, nt, 26); us = J['frame_ms'] * 1000 / len(R); P = R[:, 4 + 26 * i].astype(np.int64); P = P[(P >= a) & (P < b)]; u, c = np.unique(P, return_counts=True); T = dict(zip(u.tolist(), c.tolist())); print('%.0f us' % (len(P) * us))
for x in range(a, b, 4):
    m = T.get(x, 0) * us
    if m >= mn: print('%7.1f  %x  %s' % (m, x, d.line(x)))
