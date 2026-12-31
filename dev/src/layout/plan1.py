"""Quick block plan for a first test of the idea (the careful one is heat.py): every block with a sample, plus the way from the function's start to it and on to the next known block.
plan1.py out.json [KB]"""
import sys, os, json, collections, heapq; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm18l'
import numpy as np, prof; from cfg import CFG
KB = int(A[1]) if len(A) > 1 else 640; W = {'k1': 1.0, 'k0': 1.0, 'mgd': 1.0, 'mgd0': 1.0, 'mgc': .5, 'mgc0': .5, 's5': .3, 's4': .2, 'h2_none': .2, 'j1_hit': .2}
G = CFG(); n = len(G.start); H = {}; tw = sum(W.values())
for k, g in W.items():
    J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(k, nt, pw)
    for i, t in enumerate(J['threads']):
        T = R[:, 4 + pw * i].astype(np.int64); T = T[(T >= 0x10200) & (T < 0xa39a34)]; b = np.searchsorted(G.start, T, 'right') - 1; ok = (b >= 0) & (T < np.asarray(G.end)[np.maximum(b, 0)]); H.setdefault(t, np.zeros(n)); np.add.at(H[t], b[ok], g * J['frame_ms'] / len(R) / tw)
        # calls prove that the block with the call ran: a little weight
        F = R[:, 5 + pw * i:4 + pw * (i + 1)].astype(np.int64).ravel(); F = np.unique(F[(F >= 0x10204) & (F < 0xa39a34)]) - 4; b = np.searchsorted(G.start, F, 'right') - 1; ok = (b >= 0) & (F < np.asarray(G.end)[np.maximum(b, 0)]); H[t][b[ok]] += 1e-7
names = list(H); X = np.array([H[t] for t in names]); w = X.sum(0); th = X.argmax(0); hot = w > 0; print('Bloecke', n, 'gesehen', int(hot.sum()), 'KB', int((np.asarray(G.end) - G.start)[hot].sum()) >> 10)
own = np.asarray(G.owner); mem = collections.defaultdict(list)
for i in range(n): mem[int(own[i])].append(i)
size = np.asarray(G.end) - np.asarray(G.start); add = np.zeros(n, bool)
for f in np.unique(own[hot]).tolist():
    B = mem[f]; S = set(B); e = B[0]
    # cheapest way (few new bytes) from the start of the function to every hot block, and from every hot block to a hot block or a return
    for direction in (0, 1):
        g = {b: [s for s in G.succ(b) if s in S] for b in B}
        if direction:
            r = {b: [] for b in B}
            for b in B:
                for s in g[b]: r[s].append(b)
            src = [b for b in B if hot[b] or not g[b]]; nb = r
        else: src = [e] + [b for b in B if hot[b]]; nb = g
        D = {b: 0 for b in src}; P = {}; Q = [(0, b) for b in src]; heapq.heapify(Q)
        if not direction: D = {e: 0}; Q = [(0, e)]
        while Q:
            d, b = heapq.heappop(Q)
            if d > D[b]: continue
            for s in nb[b]:
                c = d + (0 if hot[s] else int(size[s]) + 8)
                if s not in D or c < D[s]: D[s] = c; P[s] = b; heapq.heappush(Q, (c, s))
        for b in B:
            if not hot[b]: continue
            x = b
            while x in P: x = P[x]; add[x] |= not hot[x]
    add[e] |= not hot[e]
sel = hot | add; print('dazu', int(add.sum()), 'Bloecke; zusammen KB', int(size[sel].sum()) >> 10)
fw = collections.defaultdict(float); ft = {}
for f, L in mem.items():
    s = [b for b in L if sel[b]]
    if s: v = X[:, s].sum(1); fw[f] = float(v.sum()); ft[f] = int(v.argmax()); 
order = sorted(fw, key=lambda f: -fw[f] / sum(int(size[b]) for b in mem[f] if sel[b])); tot = 0; take = []
for f in order:
    k = sum(int(size[b]) for b in mem[f] if sel[b])
    if tot + k <= KB * 1024: take.append(f); tot += k
o = {t: i for i, t in enumerate(['main', 'server', 'helper', 'draw', 'sound', 'async'])}; take.sort(key=lambda f: (o[names[ft[f]]], int(G.start[mem[f][0]]))); R = []
OWN = 0xdc3700
for f in take:
    for b in mem[f]:
        if not sel[b]: continue
        a, e = int(G.start[b]), int(G.end[b])
        if not 0x10200 <= a < e <= 0xa39a34: continue
        if R and R[-1][1] == a: R[-1][1] = e
        else: R.append([a, e])
json.dump(dict(ranges=[['%x' % a, '%x' % e] for a, e in R]), open(A[0], 'w', newline='\n')); print(len(take), 'Funktionen', len(R), 'Bereiche', tot >> 10, 'KB', collections.Counter(names[ft[f]] for f in take))
