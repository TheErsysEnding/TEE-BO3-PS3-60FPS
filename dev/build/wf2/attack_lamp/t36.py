"""t36.py: which words of the main program differ between bo3zmt35s (tested) and bo3zmt36s (new build of the lead)?  Only the places the lamp part relies on are listed one by one."""
import struct, sys
def segs(f):
    b = open(f, 'rb').read(); o = struct.unpack_from('>Q', b, 0x20)[0]; n = struct.unpack_from('>H', b, 0x38)[0]; R = []
    for i in range(n):
        t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', b, o + 56 * i)
        if t == 1 and fs: R.append((va, b[off:off + fs]))
    return R
A, B = (segs('@BO3@/build/%s.elf' % n) for n in ('bo3zmt35s', 'bo3zmt36s')); D = []
print('segments', [(hex(v), len(d)) for v, d in A], [(hex(v), len(d)) for v, d in B])
def w(S, a):
    for v, d in S:
        if v <= a < v + len(d) - 3: return struct.unpack_from('>I', d, a - v)[0]
for v, d in A:
    for a in range(v, v + len(d) - 3, 4):
        if a >= 0xd15580 and a < 0xdc3600: continue
        x, y = w(A, a), w(B, a)
        if x != y: D.append((a, x, y))
print(len(D), 'words differ outside d15580..dc3600'); P = [('jump into the lists', 0x3dc0dc, 0x3dc1c4), ('writing of the jump', 0x3cdd34, 0x3cde00), ('steps of the drawing thread', 0x3ce6d0, 0x3cf400), ('execute frame', 0x3c7378, 0x3c7800), ('target set-up', 0x426fc0, 0x427200), ('block used again', 0x40f5b0, 0x40fa00), ('picture handed over', 0x410600, 0x410900), ('start of the depth jobs', 0x4184a8, 0x418900), ('lists of the things', 0x3dcf00, 0x3dd600)]
for n, a, b in P: print('%-28s %x..%x:' % (n, a, b), ', '.join('%x %08x -> %s' % (p, x, '%08x' % y if y is not None else '-') for p, x, y in D if a <= p < b) or 'the same')
near = [d for d in D if not any(a <= d[0] < b for _, a, b in P)]; import itertools; G = []
for a, x, y in near:
    if G and a - G[-1][1] <= 64: G[-1][1] = a; G[-1][2] += 1
    else: G.append([a, a, 1])
print(len(G), 'other groups:', ' '.join('%x..%x(%d)' % tuple(g) for g in G)[:3000])
