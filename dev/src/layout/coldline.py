"""What does a code line cost that runs once per picture?  Follows only blocks that must run (they dominate the way out) from a frame function down through calls with a single call site."""
import sys, os, json, collections; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof; from cfg import *
G = CFG(); st = np.asarray(G.start); en = np.asarray(G.end); own = np.asarray(G.owner); ent = np.asarray(G.entry); kind = np.asarray(G.kind); call = np.asarray(G.call); mem = collections.defaultdict(list)
for i in range(len(st)): mem[int(own[i])].append(i)
sites = collections.Counter(int(c) for c, k in zip(call, kind) if k == CALL and c > 1)
def must(fi):
    """blocks that every run through the function passes (removing one of them cuts start from exit)"""
    B = mem[fi]; S = set(B); g = {b: [s for s in G.succ(b) if s in S] for b in B}; X = {b for b in B if kind[b] in (RET, CRET, TAIL, CTAIL)}
    if not X or len(B) > 1500: return []
    def reach(cut):
        seen = {B[0]} - {cut}; Q = list(seen)
        while Q:
            for s in g[Q.pop()]:
                if s != cut and s not in seen: seen.add(s); Q.append(s)
        return bool(seen & X)
    return [b for b in B if not reach(b)]
def tree(roots):
    done = {}; Q = [int(np.searchsorted(ent, r)) for r in roots]
    while Q:
        fi = Q.pop()
        if fi in done: continue
        M = must(fi); done[fi] = M
        for b in M:
            c = int(call[b])
            if kind[b] == CALL and c > 1 and sites[c] == 1 and c in idx: Q.append(idx[c])
    return done
idx = {int(a): i for i, a in enumerate(ent)}
for t, roots in (('main', (0x5b5160, 0x16dee0, 0x41d668, 0xd1e70, 0x1e4de4)), ('server', (0x5e7db0, 0x328340))):
    D = tree(roots); L = collections.defaultdict(list)
    for fi, M in D.items():
        for b in M:
            for a in range(int(st[b]), int(en[b]), 4): L[a >> 7].append(a)
    ncall = sum(1 for M in D.values() for b in M if kind[b] in (CALL, ICALL))
    for k in ('k1', 'k0'):
        J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R) * 1000; i = J['threads'].index(t); T = R[:, 4 + 26 * i].astype(np.int64); u, c = np.unique(T, return_counts=True); C = dict(zip(u.tolist(), c.tolist()))
        first = [C.get(min(v), 0) for v in L.values()]; aft = {int(en[b]) for M in D.values() for b in M if kind[b] in (CALL, ICALL)}
        f1 = sum(C.get(a, 0) for a in aft); rest = sum(C.get(a, 0) for v in L.values() for a in v if a != min(v) and a not in aft); n = sum(len(v) for v in L.values())
        print(k, t, len(D), 'Funktionen', len(L), 'Zeilen', n, 'Befehle; je Zeile erster Befehl %.0f ns; je uebrigem Befehl %.1f ns; je Rueckkehr aus einem Aufruf %.0f ns' % (1000 * sum(first) * us / len(L), 1000 * rest * us / (n - len(L)), 1000 * f1 * us / max(1, len(aft))))
