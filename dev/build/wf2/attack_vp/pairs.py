"""All pairs vertex program / pixel program of the map (technique sets): does a pixel program read a component that the new vertex program does not write any more?"""
import sys, struct, collections, json; sys.path.insert(0, '@BO3@/build/wf2/fpload'); sys.stdout.reconfigure(encoding='utf8')
import dump as D
S = D.Snap('r20c'); R = {int(k, 16): v for k, v in json.load(open('fpreads.json')).items()}; nm = {x['pool']: x['name'] for x in D.assets(S)}
def rd(f):
    d = open(f, 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; W = {}
    for _ in range(n): a, nw = struct.unpack_from('<2I', d, k); W[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
    return W
ON = ['HPOS','COL0','COL1','BFC0','BFC1','FOG','PSZ','TEX0','TEX1','TEX2','TEX3','TEX4','TEX5','TEX6','TEX7','TEX8','TEX9']
def outs(B):
    r = collections.defaultdict(set); i = 3
    while B[i] & 0x3ffff == 0xb80:
        n = B[i] >> 18
        for k in range(0, n, 4):
            w = B[i + 1 + k:i + 5 + k]; o = w[3] >> 2 & 31
            if o < 17: r[ON[o]] |= {c for c in range(4) if (w[3] >> (16 - c) if w[0] >> 30 & 1 else w[3] >> (20 - c)) & 1}
        i += 1 + n
    return r
O = rd('v19.bin'); N = rd(sys.argv[1] if len(sys.argv) > 1 else 'out_dual5.bin'); dif = {}
for a in O:
    o = outs(O[a]); q = outs(N[a]); d = {k: o[k] - q[k] for k in o if o[k] - q[k]}
    if d: dif[a] = d
print(len(dif), 'programs write less than before:', collections.Counter((k, ''.join('xyzw'[c] for c in sorted(v))) for d in dif.values() for k, v in d.items()))
# every technique set in the pool (type 9)
T = [int(x) for x in S.words(0x14f2780 + 24 * 9, 6)]; free = set(); f = T[5]
while f: free.add(f); f = S.u32(f)
pairs = collections.Counter(); bad = collections.Counter(); novs = 0; unk = collections.Counter()
for i in range(T[2]):
    a = T[0] + T[1] * i
    if a in free: continue
    w = [int(x) for x in S.words(a, 40)]
    for t in w[3:40]:
        if not 0x30000000 <= t < 0x3a000000: continue
        n = S.u32(t + 4) & 0xffff
        for p in range(min(n, 8)):
            vs, ps = S.u32(t + 8 + 40 * p + 4), S.u32(t + 8 + 40 * p + 8)
            if not vs: novs += 1; continue
            blk = S.u32(vs + 4) + 16; pairs[blk, ps] += 1
print(len(pairs), 'different pairs,', len({v for v, p in pairs}), 'vertex programs,', len({p for v, p in pairs}), 'pixel programs; vertex programs not in my list:', len({v for v, p in pairs if v not in O}))
lost = collections.Counter()
for (v, p), c in pairs.items():
    if v not in dif: continue
    if p not in R: unk[nm.get(p, '%x' % p)] += 1; continue
    for k, s in dif[v].items():
        h = {('xyzw'.index(c)) for c in R[p].get(k, '')} & s
        if h: lost[k, ''.join('xyzw'[c] for c in sorted(h)), nm.get(p), '%x' % v] += 1
print('pairs whose pixel program could not be read (fixed programs):', dict(unk)); print('pairs that read something that is no longer written:', dict(lost))
used = collections.Counter(v in dif for v, p in pairs); print('pairs with changed outputs:', used[True])
json.dump(sorted({'%x %x' % k for k in pairs}), open('pairs.json', 'w'))
