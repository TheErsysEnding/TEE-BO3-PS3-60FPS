"""Time per kind of instruction (sampling): what a binary optimiser could take away. opcost.py profile thread"""
import sys, os, json, collections; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof; from cfg import *
G = CFG(); k, t = A[0], A[1]; J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R); i = J['threads'].index(t); T = R[:, 4 + 26 * i].astype(np.int64)
u, c = np.unique(T[(T >= 0x10204) & (T < 0xdca620)], return_counts=True)
def cls(w):
    op = w >> 26; x = w >> 1 & 0x3ff
    if w == 0x60000000: return 'nop'
    if op == 30: 
        rot = (w >> 11 & 31) | (w & 2) << 4; mb = (w >> 6 & 31) | (w & 32); ty = w >> 2 & 7
        return 'clrldi 32' if ty == 0 and rot == 0 and mb == 32 else 'rld*'
    if op == 24 and not w & 0xffff: return 'mr (ori 0)'
    if op in (12, 13, 14, 15, 24, 25, 26, 27, 28, 29, 20, 21, 7, 8): return 'einfache Rechnung mit Zahl'
    if op == 31 and x in (266, 10, 40, 8, 28, 444, 316, 124, 60, 412, 104, 234, 202, 136, 200, 522, 552, 520): return 'einfache Rechnung'
    if op == 31 and x in (986, 954, 922): return 'exts'
    if op == 31 and x in (24, 27, 536, 539, 792, 794, 824, 826, 26, 58): return 'schieben'
    if op == 31 and x in (235, 233, 75, 11, 73, 9): return 'mal'
    if op == 31 and x in (491, 459, 489, 457): return 'geteilt'
    if op in (10, 11) or op == 31 and x in (0, 32): return 'vergleich'
    if op in (16, 18, 19): return 'sprung'
    if op in (32, 33, 34, 35, 40, 41, 42, 43, 46, 48, 49, 50, 51) or op == 58: return 'laden vom Stapel' if (w >> 16 & 31) == 1 else 'laden'
    if op == 31 and x in (23, 21, 87, 279, 343, 341, 535, 599, 53, 55, 119, 311, 375, 373, 567, 631, 103, 359, 7, 39, 71, 519, 551, 775, 807, 6, 38, 534, 790, 532): return 'laden'
    if op in (36, 37, 38, 39, 44, 45, 47, 52, 53, 54, 55) or op == 62: return 'schreiben Stapel' if (w >> 16 & 31) == 1 else 'schreiben'
    if op == 31 and x in (151, 149, 215, 407, 663, 727, 983, 181, 183, 247, 439, 695, 759, 231, 487, 135, 167, 199, 647, 679, 903, 935, 662, 918, 660): return 'schreiben'
    if op == 31 and x in (20, 84, 150, 214, 598, 86, 278, 246, 1014, 54): return 'Sperren/Cache'
    if op == 31 and x in (339, 467, 19, 144, 371): return 'Sonderregister'
    if op in (59, 63): 
        y = w >> 1 & 31
        return 'float vergleich' if op == 63 and x in (0, 32) else 'float teilen/wurzel' if y in (18, 22) else 'float'
    if op == 4: return 'vektor'
    return 'sonst %d/%d' % (op, x)
C = collections.Counter(); N = collections.Counter()
for a, n in zip(u.tolist(), c.tolist()):
    if a < 0xa39a34: C[cls(G.w(a))] += n
    else: C['eigener Code'] += n
s = sum(C.values()); print(k, t, 'zusammen %.2f ms' % (s * us))
for x, n in C.most_common(30): print('%-28s %.2f ms  %.1f %%' % (x, n * us, 100 * n / s))
