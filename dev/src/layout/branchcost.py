"""What does the first instruction of a block cost compared with a simple instruction of the same block?  Same block = same number of runs, so the ratio is free of the question how often it ran.
Only integer instructions are taken for comparison whose value does not come from a load a few instructions before.  branchcost.py profile thread"""
import sys, os, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof; from cfg import *
G = CFG(); st = np.asarray(G.start).tolist(); en = np.asarray(G.end).tolist(); own = np.asarray(G.owner); ent = set(np.asarray(G.entry).tolist()); kind = np.asarray(G.kind)
J = json.load(open(prof.D + A[0] + '.prj')); nt = len(J['threads']); R = prof.load(A[0], nt, 26); us = J['frame_ms'] / len(R); i = J['threads'].index(A[1]); T = R[:, 4 + 26 * i].astype(np.int64); T = T[(T >= 0x10200) & (T < 0xa39a34)]
cnt = np.bincount((T - 0x10000) >> 2, minlength=(0xa39a34 - 0x10000) >> 2)
simple = lambda w: (w >> 26) in (14, 15, 24, 28, 20, 21) or (w >> 26 == 31 and (w >> 1 & 0x3ff) in (266, 40, 444, 28, 24, 536, 922, 954, 986))
def regs(w):
    op = w >> 26; d, a, b = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31
    if op in (14, 15): return d, [a] if a else []
    if op in (24, 28, 20, 21): return a, [d]
    x = w >> 1 & 0x3ff
    return (d, [a, b]) if x in (266, 40) else (a, [d, b])
C = collections.defaultdict(lambda: [0, 0, 0, 0]); prev = {e: k for k, e in enumerate(en)}
for k in range(len(st)):
    a, e = st[k], en[k]; n = (e - a) // 4
    if n < 4: continue
    c = cnt[(a - 0x10000) >> 2:(e - 0x10000) >> 2]
    if c.sum() < 1: continue
    typ = 'Funktionsanfang' if a in ent else 'hinter Aufruf' if k and en[k - 1] == a and kind[k - 1] in (CALL, ICALL) else 'Sprungziel' if not (k and en[k - 1] == a and kind[k - 1] in (FALL, COND)) else 'erreichbar beides'
    load = {}; s = m = 0
    for j in range(n):
        w = G.w(a + 4 * j); op = w >> 26
        if j and simple(w):
            d, src = regs(w)
            if not any(j - load.get(r, -99) < 12 for r in src) and not (a + 4 * j) & 0x7f == 0: s += int(c[j]); m += 1
            if d in load and all(j - load.get(r, -99) >= 12 for r in src): load.pop(d)
            elif any(j - load.get(r, -99) < 12 for r in src): load[d] = max(load.get(r, -99) for r in src)
        elif 32 <= op <= 47 or op == 58 or op == 31 and (w >> 1 & 0x3ff) in (23, 87, 279, 21, 343, 341): load[w >> 21 & 31] = j
    if m: z = C[typ]; z[0] += int(c[0]) * m; z[1] += s; z[2] += 1; z[3] += int(c[0])
print(A, 'je Bild'); 
for t, (f, s, n, c0) in sorted(C.items()): print('  %-18s %5d Bloecke: erster Befehl %.2f ms = %.1f mal so lang wie ein einfacher Befehl desselben Blocks' % (t, n, c0 * us, f / max(1, s)))
