"""which file (zone) every vertex program belongs to, and which figure programs are mixed in one technique set / one material across files"""
import sys, struct, collections, json; sys.path.insert(0, '@BO3@/build/wf2/fpload'); sys.stdout.reconfigure(encoding='utf8')
from dump import *; from zones import *
S = Snap('r20c'); d = open('@BO3@/build/wf2/attack_vp/v19.bin', 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; FIG = set(); ALL = set()
for _ in range(n):
    a, nw = struct.unpack_from('<2I', d, k); ALL.add(a)
    if nw > 12 and struct.unpack_from('<I', d, k + 8 + 20)[0] >> 27 == 17: FIG.add(a)
    k += 8 + 4 * nw
import inspect
import zones as ZM
print([x for x in dir(ZM) if not x.startswith('_')][:60])
e = [int(x) for x in S.words(0x14f2780 + 24 * 8, 6)]; print('pool 8:', ['%x' % x for x in e], 'name', S.cs(S.u32(e[0]), 80))
print('pool 8: address %x, item %d bytes, room %d, used %d' % (e[0], e[1], e[2], e[4]))
ZN = {}
for z in range(33):
    b = S.rd(ZB - 64 + 80 * z, 80)
    if any(b): ZN[z] = (b[:32].split(b'\0')[0].decode('latin1'), struct.unpack('>20I', b))
EN = entries(S); Z = {}
for i, t, h, z, f, o in EN:
    if t == 8: Z.setdefault(h, []).append((z, bool(o)))
free = set(); f = e[5]
while f: free.add(f); f = S.u32(f)
V = {}
for i in range(e[2]):
    p = e[0] + 16 * i
    if p in free: continue
    w = [int(x) for x in S.words(p, 4)]
    if not w[1]: print('entry without program', '%x' % p, S.cs(w[0], 60)); continue
    V[p] = (S.cs(w[0], 80), w[1] + 16, w[2], w[3])
print(len(V), 'vertex programs in the pool; blocks in my list:', sum(v[1] in ALL for v in V.values()), 'of', len(ALL), '; two entries with the same block:', len(V) - len({v[1] for v in V.values()}))
raw = S.rd(ZB - 80, 80 * 34)
print('zone table (first 34 entries, words):')
for z in range(34):
    b = raw[80 * z:80 * z + 80]
    if any(b): print('  ', z, ' '.join('%08x' % x for x in struct.unpack('>20I', b)), ''.join(chr(c) if 32 <= c < 127 else '.' for c in b))
C = collections.Counter(); F = collections.Counter()
for p, v in V.items():
    zz = tuple(sorted(Z.get(p, [('?', 0)]))); C[zz] += 1
    if v[1] in FIG: F[zz] += 1
print('programs per zone:', dict(C)); print('figure programs per zone:', dict(F))
# techniques: which zones' vertex programs meet in one technique set
T = [int(x) for x in S.words(0x14f2780 + 24 * 9, 6)]; fr = set(); f = T[5]
while f: fr.add(f); f = S.u32(f)
M = collections.Counter(); names = collections.defaultdict(set)
for i in range(T[2]):
    a = T[0] + T[1] * i
    if a in fr: continue
    w = [int(x) for x in S.words(a, 40)]; vs = set()
    for t in w[3:40]:
        if not 0x30000000 <= t < 0x3a000000: continue
        for q in range(min(S.u32(t + 4) & 0xffff, 8)):
            v = S.u32(t + 8 + 40 * q + 4)
            if v in V and V[v][1] in FIG: vs.add(v)
    if vs: zz = tuple(sorted({Z[v][0][0] if v in Z else '?' for v in vs})); M[zz] += 1; names[zz].add(S.cs(w[0], 60))
print('technique sets with figure programs, by the files their figure programs come from:', dict(M)); print({k: sorted(v)[:6] for k, v in names.items()})
print('names of the figure programs:', collections.Counter(v[0].split('#')[0] for v in V.values() if v[1] in FIG))
