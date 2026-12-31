"""cmpsurf.py: surfaces and keys that the simulated job fx_draw writes against what the running game left in the snapshot"""
import sys, struct, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap('fire'); u = S.u32; FE = u(0xe0be58); print('frame data %x' % FE)
for v in ('old', 'new'):
    b = open('@BO3@/build/wf2/attack_sprite/x/%s_fire.out' % v, 'rb').read(); o = 0; R = []
    while o < len(b): a, n = struct.unpack_from('>2I', b, o); R.append((a, n, b[o + 8:o + 8 + n])); o += 8 + n
    same = [(a, n) for a, n, d in R if S.ok(a, n) and S.rd(a, n) == d]; print(v, 'records', len(R), 'bytes', sum(n for _, n, _ in R), '| identical with the snapshot', len(same), 'bytes', sum(n for _, n in same))
    C = collections.Counter(); 
    for a, n, d in R: C['%x' % (a >> 16), S.ok(a, n) and S.rd(a, n) == d] += n
    for k, x in sorted(C.items()): print('   ', k, x)
    if v == 'new':
        M = collections.Counter(d[15] for a, n, d in R if FE + 0x40000 <= a < FE + 0x44000 and n == 16); T = collections.Counter()
        for a, n, d in R:
            if FE + 0x40000 <= a < FE + 0x44000 and n == 16: T[d[15]] += struct.unpack_from('>I', d)[0]
        print('   marks: surfaces', {hex(k): x for k, x in M.items()}, 'triangles', {hex(k): x for k, x in T.items()})
