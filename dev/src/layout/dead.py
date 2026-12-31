"""Functions nobody can reach: no direct branch from living code, and nobody holds the address of their descriptor (conservative: every data word and every lis/addi pair that looks like the address counts)"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/src/layout'); import numpy as np; from cfg import *
G = CFG(); f = open(ORIG, 'rb').read(); W = np.frombuffer(f[:0xdd0000 - 0x10000 & ~3], '>u4').astype(np.int64) if False else G.W.astype(np.int64)
from seg import off
o = off(f, 0xdd0000); D = np.frombuffer(f[o:o + 0x763dc], '>u4').astype(np.int64); da = 0xdd0000 + 4 * np.arange(len(D)); isopd = (da >= OPD) & (da < OPD + OPDSIZE)
desc = {int(D[(a - 0xdd0000) >> 2]): a for a in range(OPD, OPD + OPDSIZE, 8)}      # entry -> descriptor
allw = set(D[~isopd].tolist()) | set(np.frombuffer(f[off(f, 0xa3cc00):off(f, 0xa3cc00) + 0xcd500], '>u4').astype(np.int64).tolist())
# addresses built in code: every lis value combined with every low half within the next 40 instructions with the same register
T0, T1 = 0x10200, 0xa39a34; i0 = (T0 - 0x10000) >> 2; X = W[i0:(T1 - 0x10000) >> 2]; op = X >> 26; built = collections.defaultdict(set)      # descriptor address -> places
lis = np.flatnonzero((op == 15) & ((X >> 16 & 31) == 0) & np.isin(X & 0xffff, [0xdd, 0xde, 0xdf]))
for i in lis.tolist():
    r = X[i] >> 21 & 31; hi = (int(X[i]) & 0xffff) << 16
    for j in range(i + 1, min(i + 400, len(X))):
        x = int(X[j]); p = x >> 26
        if p in (12, 13, 14) and (x >> 16 & 31) == r: built[(hi + ((x & 0xffff ^ 0x8000) - 0x8000)) & 0xffffffff].add(T0 + 4 * i)
        elif p == 24 and (x >> 21 & 31) == r: built[hi | x & 0xffff].add(T0 + 4 * i)
st, en, own, kind, call, jump = [np.asarray(getattr(G, n)) for n in ('start', 'end', 'owner', 'kind', 'call', 'jump')]; ent = np.asarray(G.entry); n = len(ent); size = np.zeros(n, int); np.add.at(size, own, en - st)
idx = {int(a): i for i, a in enumerate(ent)}; edge = collections.defaultdict(set)
for b in range(len(st)):
    if kind[b] in (CALL, STOP) and call[b] > 1 and int(call[b]) in idx: edge[int(own[b])].add(idx[int(call[b])])
    if jump[b] >= 0 and own[jump[b]] != own[b]: edge[int(own[b])].add(int(own[jump[b]]))
for a, L in built.items():
    if OPD <= a < OPD + OPDSIZE and not (a & 7):
        t = int(D[(a - 0xdd0000) >> 2])
        if t in idx:
            for p in L:
                b = np.searchsorted(st, p, 'right') - 1; edge[int(own[b])].add(idx[t])
root = [idx[e] for e, a in desc.items() if a in allw and e in idx]; root += [idx[a] for a in (0x10230,) if a in idx]
ep = struct.unpack_from('>Q', f, 24)[0]; e = struct.unpack_from('>I', f, off(f, ep))[0]; root.append(idx[e]); print('Funktionen', n, 'Deskriptoren', len(desc), 'davon in Daten genannt', len(root))
live = set(root); Q = list(root)
while Q:
    for t in edge[Q.pop()]:
        if t not in live: live.add(t); Q.append(t)
dead = [i for i in range(n) if i not in live]; print('tot:', len(dead), 'Funktionen', int(size[dead].sum()) >> 10, 'KB von', int(size.sum()) >> 10); np.save('@BO3@/build/wf1/lead/dead.npy', ent[dead])
# contiguous dead stretches
R = []; dd = set(dead)
for i in range(n):
    if i in dd:
        if R and R[-1][2] == i - 1: R[-1][2] = i
        else: R.append([i, i, i])
S = sorted(((int(ent[k + 1] if k + 1 < n else T1) - int(ent[a]), int(ent[a])) for a, _, k in R), reverse=True); print([('%x' % a, s) for s, a in S[:20]], 'ab 4 KB zusammen', sum(s for s, a in S if s >= 4096) >> 10, 'KB')
import json; H = json.load(open('@BO3@/build/wf1/lead/plan1.json'))['ranges']; h = {int(own[np.searchsorted(st, int(a, 16), 'right') - 1]) for a, e in H}; print('davon in Stichproben gesehen (muss 0 sein):', len(h & dd), ['%x' % ent[i] for i in list(h & dd)[:10]])
