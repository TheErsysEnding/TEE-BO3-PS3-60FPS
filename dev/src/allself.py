"""allself.py top profile...: own time per function added up over all threads (ms per picture), average of the profiles, with the share of every thread"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import numpy as np, prof
from elfppc import Elf
E = Elf('@BO3@/build/patch/zm_all10.elf') if False else None
import bisect
sys.path.insert(0, '@BO3@/src/layout'); from cfg import CFG; G = CFG(); en = [int(x) for x in G.entry]
T = collections.defaultdict(lambda: collections.Counter()); top = int(A[0])
for k in A[1:]:
    J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R)
    for i, t in enumerate(J['threads']):
        P = R[:, 4 + 26 * i].astype(np.int64); P = P[(P >> 31 == 0) & (P >= 0x10000)]; u, c = np.unique(P, return_counts=True)
        for a, n in zip(u.tolist(), c.tolist()): T[en[bisect.bisect_right(en, a) - 1]][t] += n * us / len(A[1:])
S = sorted(T, key=lambda f: -sum(T[f].values())); s = 0
for f in S[:top]: x = sum(T[f].values()); s += x; print('%7x %5.2f  (%5.2f)  %s' % (f, x, s, '  '.join('%s %.2f' % y for y in T[f].most_common() if y[1] > 0.004)))
