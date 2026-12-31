"""First simple plan for testing the layout tool: whole functions, hottest per KB first, grouped by the thread that uses them most.
plan0.py out.json [KB]"""
import sys, os, json, collections, struct; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm18l'
import numpy as np, prof
KB = int(A[1]) if len(A) > 1 else 640; W = {'mgd': 1.0, 'mgd0': 1.0, 'mgc': .5, 'mgc0': .5, 's5': .3, 's4': .2}
f = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); word = lambda a: struct.unpack_from('>I', f, a - 0x10000)[0]
H = collections.defaultdict(lambda: collections.Counter())
for n, g in W.items():
    J = json.load(open(prof.D + n + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(n, nt, pw)
    for i, t in enumerate(J['threads']):
        T = R[:, 4 + pw * i].astype(np.int64); T = T[(T >= 0x10200) & (T < 0xa39a34)]; u, c = np.unique(T, return_counts=True)
        for a, k in zip(u.tolist(), c.tolist()): H[prof.fstart(a)][t] += k * g / len(R) * J['frame_ms']
E = prof.E; L = []
for s, c in H.items():
    e = E.fend(s); w = word(s); t = ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000
    if s < 0x10200 or e > 0xa39a34 or (w >> 26 == 18 and s + t >= 0xdc3700): continue        # replaced by our own code
    L.append((sum(c.values()) / (e - s), s, e, c.most_common(1)[0][0]))
L.sort(reverse=True); tot = 0; P = []
for d, s, e, t in L:
    if tot + e - s > KB * 1024 or any(s < y and x < e for x, y, z in P): continue
    P.append((s, e, t)); tot += e - s
def reach(s, e):
    """the instructions of a function that can be reached from its start (constants lie between and behind the functions)"""
    V = set(); S = [s]
    while S:
        x = S.pop()
        while s <= x < e and x not in V:
            v = word(x); op = v >> 26
            if op in (0, 1, 2, 5, 6, 9, 22, 57, 60, 61): break
            V.add(x)
            if op == 18:
                t = x + (((v & 0x3fffffc) ^ 0x2000000) - 0x2000000)
                if not v & 1: x = t; continue
            elif op == 16: S.append(x + (((v & 0xfffc) ^ 0x8000) - 0x8000))
            elif op == 19 and (v >> 1 & 0x3ff) in (16, 528) and not v & 1 and (v >> 21 & 20) == 20: break
            x += 4
    V = sorted(V); R = []
    for x in V:
        if R and R[-1][1] == x: R[-1][1] = x + 4
        else: R.append([x, x + 4])
    return R
o = {t: i for i, t in enumerate(['main', 'server', 'helper', 'draw', 'sound', 'async'])}; P.sort(key=lambda r: (o[r[2]], r[0]))
json.dump(dict(ranges=[['%x' % x, '%x' % y] for a, e, t in P for x, y in reach(a, e)]), open(A[0], 'w', newline='\n')); print(len(P), 'Funktionen', tot >> 10, 'KB', collections.Counter(r[2] for r in P))
