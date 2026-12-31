"""Who pays for function calls: time of the first instruction of functions, split by how the function is called (one direct call site, several, only through pointers) and by the size of its hot part"""
import sys, os, json, collections; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof; from cfg import *
G = CFG(); st = np.asarray(G.start); en = np.asarray(G.end); own = np.asarray(G.owner); ent = np.asarray(G.entry); kind = np.asarray(G.kind); call = np.asarray(G.call); jump = np.asarray(G.jump)
sites = collections.Counter(int(c) for c, k in zip(call, kind) if k in (CALL, STOP) and c > 1); idx = {int(a): i for i, a in enumerate(ent)}
for k in ('k1', 'k0'):
    J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); R = prof.load(k, nt, 26); us = J['frame_ms'] / len(R)
    for t in ('main', 'server', 'helper'):
        i = J['threads'].index(t); RR = R[:, 4 + 26 * i:4 + 26 * i + 3].astype(np.int64); T = RR[:, 0]; m = np.isin(T, ent); F = T[m]; LR = RR[m, 1]
        w = G.W[np.clip((LR - 4 - B) >> 2, 0, len(G.W) - 1)].astype(np.int64); direct = (LR >= 0x10204) & (LR < 0xa39a34) & (w >> 26 == 18) & (w & 1 == 1)
        C = collections.Counter(); 
        for f, d in zip(F.tolist(), direct.tolist()): C['Zeiger/anders' if not d else '1 Stelle' if sites[f] == 1 else '2-3 Stellen' if sites[f] <= 3 else 'viele Stellen'] += 1
        print(k, t, 'erster Befehl zusammen %.2f ms:' % (len(F) * us), {a: round(b * us, 2) for a, b in C.most_common()})
