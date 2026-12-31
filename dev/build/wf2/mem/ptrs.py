import sys, collections, struct, json, mmap; sys.path.insert(0, '@BO3@/build/wf2/shadow')
from sm import *
m = M('frame1'); O = [d for d in draws(m, (8, 9, 15, 16)) if not isinstance(d, tuple) and d.prim == 5 and d.R and d.idx]
S = '@BO3@/logs/snap/r20/'; J = json.load(open(S + 'snap.json'))['regions']; f = open(S + 'mem.bin', 'rb'); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
c = collections.Counter(); cnt = {}
for d in O:
    if d.step in (15, 16): a = 0x30000000 + (d.G[0x181c] & 0x7fffffff) + 2 * d.R[0][0]; c[a, d.step] += sum(n for f_, n in d.R); cnt[a] = sum(n for f_, n in d.R)
for (a, st), n in c.most_common(12):
    H = []; p = struct.pack('>I', a)
    for r in J:
        k = mm.find(p, r[3], r[3] + r[1])
        while k >= 0 and len(H) < 6: H.append(int(r[0], 16) + k - r[3]); k = mm.find(p, k + 1, r[3] + r[1])
    print('step', st, hex(a), 'drawn indices', n, 'per draw', cnt[a], 'pointers at', [hex(h) for h in H])
    for h in H[:2]:
        for r in J:
            b = int(r[0], 16)
            if b <= h < b + r[1]: o = r[3] + h - b; print('     ', hex(h - 48), mm[o - 48:o].hex(' ', 4)); print('     ', hex(h), mm[o:o + 64].hex(' ', 4))
