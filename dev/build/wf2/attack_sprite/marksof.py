"""marksof.py: surfaces of the simulated job fx_draw (new words) with the material's name, triangles, marks"""
import sys, struct, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
sn = sys.argv[1]; S = Snap(sn); u = S.u32; FE = u(0xe0be58); b = open('@BO3@/build/wf2/attack_sprite/x/new_%s.out' % sn, 'rb').read(); o = 0; T = {}; K = []
while o < len(b):
    a, n = struct.unpack_from('>2I', b, o); d = b[o + 8:o + 8 + n]; o += 8 + n
    if FE + 0x40000 <= a < FE + 0x44000 and n == 16: T[(a - FE - 0x40000) // 16] = d
    if n == 8: K.append(struct.unpack('>Q', d)[0])
R = collections.Counter(); N = collections.Counter()
for k in K:
    if k & 0xffff not in T: continue
    d = T[k & 0xffff]; m = u(0x1975580 + 4 * (k >> 32 & 0xfff)); key = (S.cs(u(m), 60), hex(d[15])); R[key] += struct.unpack_from('>I', d)[0]; N[key] += 1
for k, v in sorted(R.items()): print('%4d triangles %3d surfaces  %s  mark %s' % (v, N[k], *k))
# real surfaces of the snapshot: keys in the draw list are not known, so only the elements with blood materials: flags of their definitions
