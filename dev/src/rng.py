"""rng.py profile thread from-to [from-to ...]: own time of whole address ranges (libraries)"""
import sys, json; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k, t = A[:2]; J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); i = J['threads'].index(t); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R); P = R[:, 4 + 26 * i].astype(np.int64)
for x in A[2:]: a, b = (int(y, 16) for y in x.split('-')); print('%s %s %s %.2f ms' % (k, t, x, ((P >= a) & (P < b)).sum() * us), end='   ')
print()
