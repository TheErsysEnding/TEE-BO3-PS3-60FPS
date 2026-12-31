"""figure draws with branch bit 1 = 0: which program, how does the new program look (is the way behind the END used?), what do they draw"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/vp')
from vplib import *
def rd(f):
    d = open('@BO3@/build/wf2/attack_vp/' + f, 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; W = {}
    for _ in range(n):
        a, nw = struct.unpack_from('<2I', d, k); W[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
    return W
O = rd('v19.bin'); N = rd('out_dual5.bin')
def ins(B): 
    L = []; i = 3
    while B[i] & 0x3ffff == 0xb80: n = B[i] >> 18; L += [B[i + 1 + k:i + 5 + k] for k in range(0, n, 4)]; i += 1 + n
    return L
for name in sys.argv[1:]:
    m = Mem().cmd(name)
    for q in frame(m):
        if q.vp in O and O[q.vp][5] >> 27 == 17 and not q.bits & 2:
            a = ins(O[q.vp]); b = ins(N[q.vp]); e = [i for i, w in enumerate(b) if w[3] & 1]
            print(name.split('/')[-2], 'step', q.step, 'program %x' % q.vp, 'corners', q.n, 'bits', q.bits, '| old', len(a), 'new', len(b), 'END at', e, 'BRB target', (b[0][2] & 63) << 3 | b[0][3] >> 29, {k: getattr(q, k) for k in getattr(q, '__slots__', ()) if k in ('fp', 'addr', 'at', 'k', 'prim')})
C = collections.Counter()
for a in O:
    if O[a][5] >> 27 == 17:
        b = ins(N[a]); e = [i for i, w in enumerate(b) if w[3] & 1]; C['behind END' if e[0] < len(b) - 1 else 'version 19 layout'] += 1
print(C)
