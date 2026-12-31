"""microcode.py profile thread: time at instructions the PPE runs from its microcode memory (they block both hardware threads for at least 11 cycles) and at the instruction behind them"""
import sys, os, json, collections; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout']; A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof, d; from cfg import *
G = CFG(); k, t = A[:2]; J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] * 1000 / len(R); P = R[:, 4 + 26 * J['threads'].index(t)].astype(np.int64); u, c = np.unique(P[(P >= 0x10204) & (P < 0xa39a34)], return_counts=True); T = dict(zip(u.tolist(), c.tolist()))
def kind(w):
    o = w >> 26; x = w >> 1 & 1023; rc = w & 1
    if o == 31:
        if x in (24, 27, 536, 539, 792, 794): return 'verschieben um Register'
        if x in (343, 375, 341, 373): return 'laden mit Vorzeichen'
        if x in (19,): return 'mfcr'
        if x == 144: return 'mtcrf' if bin(w >> 12 & 255).count('1') != 1 else ''
        if rc and x not in (150, 214): return 'Punktform'
    if o in (42, 43) or o == 58 and w & 3 == 2: return 'laden mit Vorzeichen'
    if o in (23,): return 'rlwnm'
    if o == 30 and (w >> 1 & 15) in (8, 9): return 'rldcl'
    if o in (13, 28, 29): return 'Punktform' if o != 28 else 'andi.'
    if o in (20, 21, 30) and rc: return 'Punktform'
    if o in (46, 47): return 'lmw stmw'
    if o in (59, 63) and rc: return 'float Punktform'
C = collections.Counter(); N = collections.Counter(); F = collections.Counter()
for a in T:
    for b in (a, a - 4):
        q = kind(G.w(b)) if b >= 0x10204 else ''
        if q and G.block(b) >= 0: C[q] += T[a] * us; N[q] += 1; F[(q, G.func(b))] += T[a] * us; break
print('%s %s: ' % (k, t) + '  '.join('%s %.0f us (%d Stellen)' % (q, m, N[q]) for q, m in C.most_common()))
print('  ' + '  '.join('%x %s %.0f' % (f, q, m) for (q, f), m in F.most_common(14)))
