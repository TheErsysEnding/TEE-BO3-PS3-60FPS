"""object matrix c376..c379 of every draw with a figure program in the recordings: exactly the unit matrix? (bits compared); and the counters of version 19"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/vp')
from vplib import *
import inspect
FIG = set(); d = open('@BO3@/build/wf2/attack_vp/v19.bin', 'rb').read(); n, = struct.unpack_from('<I', d); k = 4
for _ in range(n):
    a, nw = struct.unpack_from('<2I', d, k)
    if nw > 12 and struct.unpack_from('<I', d, k + 8 + 20)[0] >> 27 == 17: FIG.add(a)
    k += 8 + 4 * nw
if len(sys.argv) < 2: print(inspect.getsource(frame)); print(inspect.getsource(Mem)); sys.exit()
U = [(0x3f800000, 0, 0, 0), (0, 0x3f800000, 0, 0), (0, 0, 0x3f800000, 0)]
for name in sys.argv[1:]:
    m = Mem().cmd(name); C = collections.Counter(); W = collections.Counter(); m2 = Mem()
    try:
        m2.snap(name.split('/')[-2]); t = m2.us(0x2c90e40, 4); print(name.split('/')[-2], 'counters 2c90e40:', t, 'limits: %x %x' % (m2.u(0x1b7e508) or 0, m2.u(0x2552460) or 0), 'counters of the new part 2c98800:', m2.us(0x2c98800, 8))
    except Exception as e: print(name, 'no snap.json with program data:', repr(e)[:100])
    for q in frame(m, consts=True):
        if q.vp not in FIG: continue
        M = [tuple(q.const.get((376 + i) * 4 + c, 0) for c in range(4)) for i in range(4)]
        C[q.step, q.bits & 2, M[:3] == U] += 1; W['%x' % M[3][3]] += 1
    print('   (step, bit 1, unit matrix) : draws', sorted(C.items()), 'c379.w', dict(W))
