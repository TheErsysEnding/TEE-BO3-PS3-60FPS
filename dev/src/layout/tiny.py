"""tiny.py: calls of tiny functions (one straight block, no memory writes to the stack, no further calls): how much time lies in them and at their return points; which can be replaced in place (bl + nop = room for two instructions)"""
import sys, os, json, collections; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof, d; from cfg import *
G = CFG(); st = np.asarray(G.start); en = np.asarray(G.end); own = np.asarray(G.owner); ent = np.asarray(G.entry); kind = np.asarray(G.kind); call = np.asarray(G.call); jump = np.asarray(G.jump)
W = lambda a: int(G.w(a)); T = {}
for f in ent.tolist():
    L = []; a = f
    while len(L) < 9:
        w = W(a); op = w >> 26
        if w == 0x4e800020: T[f] = L; break
        if op in (16, 17, 18, 19): break
        if op in (36, 37, 38, 39, 44, 45, 47, 52, 53, 54, 55, 62) and (w >> 16 & 31) == 1: break
        L.append(w); a += 4
sites = collections.defaultdict(list)
for b in range(len(st)):
    if kind[b] == CALL or kind[b] == STOP:
        c = int(call[b])
        if c in T: sites[c].append(int(en[b]) - 4)
if __name__ == '__main__':
    print(len(T), 'winzige Funktionen, Aufrufstellen', sum(len(v) for v in sites.values()))
    for k in ('k0', 'k1'):
        J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R)
        for t in ('main', 'server', 'helper'):
            i = J['threads'].index(t); P = R[:, 4 + 26 * i].astype(np.int64); u, c = np.unique(P, return_counts=True); C = dict(zip(u.tolist(), c.tolist())); O = collections.defaultdict(lambda: [0, 0, 0]); F = collections.Counter()
            for f, L in T.items():
                x = sum(C.get(f + 4 * j, 0) for j in range(len(L) + 1)); y = sum(C.get(s + 4, 0) for s in sites[f]); o = O[len(L)]; o[0] += x * us; o[1] += y * us; o[2] += 1 if x else 0; F[f] = (x + y) * us
            print(k, t, '  '.join('%d Befehle: %.2f+%.2f ms (%d Fkt)' % (n, *O[n]) for n in sorted(O))); print('      ', '  '.join('%x[%d] %.3f' % (f, len(T[f]), m) for f, m in F.most_common(14)))
