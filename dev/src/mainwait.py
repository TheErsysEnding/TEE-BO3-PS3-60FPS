"""mainwait.py name [min ms]: where the main thread sleeps, and what the other threads do at that moment"""
import sys, os, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, prof
k = A[0]; LIM = float(A[1]) if len(A) > 1 else .08; J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); R = prof.load(k, nt, 26).astype(np.int64); us = J['frame_ms'] / len(R)
P = [R[:, 4 + 26 * i:4 + 26 * i + 26] for i in range(nt)]; sl = [p[:, 0] >> 31 == 1 for p in P]; m = TH.index('main'); print(k, 'Bild %.2f ms' % J['frame_ms'], {TH[i]: round(float((~sl[i]).sum() * us), 2) for i in range(nt)})
def chain(r):
    c = []
    for x in [int(r[0]) & 0x7fffffff] + [int(y) for y in r[2:26]]:
        f = prof.fstart(x) if 0x10000 <= x < 0xdd0000 else 0
        if f and (not c or c[-1] != f): c.append(f)
    return c
SKIP = {0x192ec, 0x61e640, 0x63a6c0}
C = collections.Counter(); W = collections.defaultdict(collections.Counter)
for j in np.nonzero(sl[m])[0]:
    c = chain(P[m][j]); key = ' < '.join(prof.nm(f) if prof.nm(f) != '%x' % f else '%x' % f for f in c[:6]); C[key] += 1
    W[key][' '.join(sorted(TH[i] for i in range(nt) if i != m and not sl[i][j])) or 'niemand'] += 1
for key, n in C.most_common():
    if n * us < LIM: break
    print('%.2f ms  %s' % (n * us, key)); print('          wach dabei:', {a: round(b * us, 2) for a, b in W[key].most_common(6)})
# what does the helper do while the main thread sleeps
h = TH.index('helper'); C = collections.Counter()
for j in np.nonzero(sl[m] & ~sl[h])[0]:
    c = chain(P[h][j]); C[' < '.join('%x' % f for f in c[::-1][:7])] += 1
print('Helfer waehrend der Hauptthread schlaeft:'); 
for key, n in C.most_common(8): print('   %.2f ms  %s' % (n * us, key))
