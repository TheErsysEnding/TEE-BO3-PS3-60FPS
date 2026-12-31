"""lists.py snap shots: lists of brushes that the rays of the shots meet: length, first and second box test, order of the calls; ground objects 595974"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); ARG = sys.argv[1:]; sys.argv = ['x', ARG[0], '-', ARG[1]]
exec(open('@BO3@/build/wf1/r2_rays/shotcost.py', encoding='utf8').read().split('RAYS = ')[0])
import collections
RAYS = [v for _ in range(N) for v in shot()]; C = collections.Counter(); L = collections.Counter(); G = collections.Counter(); mx = [0, 0, 0]
def hl(mm): r = mm.regs.r; n = struct.unpack('>h', mm.read((r[4] & 0xffffffff) + 2, 2))[0]; C['node'] += 1; return 'original'
def h1(mm): r = mm.regs.r[29] & 0xffffffff; n = struct.unpack('>h', mm.read(r + 2, 2))[0]; ax = mm.read(r, 1)[0]; L[n] += 1; G['axis %d' % ax] += 1; return 'original'
def cnt(k):
    def f(mm): C[k] += 1; return 'original'
    return f
H = {0x599ff8: h1, 0x5999c8: cnt('5999c8'), 0x599a94: cnt('behind the first box test'), 0x599b20: cnt('behind the second'), 0x595974: cnt('595974'), 0x5959cc: cnt('  contents right'), 0x595634: cnt('  first box'), 0x5956c0: cnt('  second box'), 0x594d28: cnt('  triangles 594d28'), 0x594468: cnt('  594468'), 0x59a328: cnt('leaf box 59a328'), 0x59a41c: cnt('  leaf box touched'), 0x59a510: cnt('leaf'), 0x59a510 + 0x50: cnt('  +50'), 0x59a5b0: cnt('  ground object of a leaf')}
for a, f in H.items(): m.hook(a, py=f)
for v in RAYS: one(*v); m.reset()
q = len(RAYS); print(snap, q, 'rays; per ray:', {k: round(v / q, 2) for k, v in C.items()}); print('nodes 599f18 with the right contents, by number of brushes (0 = split, negative = split with brushes of its own in front):', {k: round(v / q, 2) for k, v in sorted(L.items())}); print(G)
m.close()
