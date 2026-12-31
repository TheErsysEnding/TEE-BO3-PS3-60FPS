import sys; sys.argv = ['x']
from base import *
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); m.quiet(); m.option('cleanstack', 1)
    print(snap, 'written', [m.r32(0x1bc9bd4 + 4 * i) for i in range(33, 60)])
    print('limits', [m.r32(0x1bc9b04 + 4 * i) for i in range(33, 60)])
    print('base', ['%x' % m.r32(0x1bc9ca4 + 4 * i) for i in range(33, 60)])
    nf, nm = m.r32(0x1bcfa14), m.r32(0x1bf461c)
    for v in range(7): print('view', v, 'seen figures', sum(x & 1 for x in m.read(0x1bf2a18 + 1024 * v, nf)), 'models', sum(x & 1 for x in m.read(0x1c0b620 + 1024 * v, nm)))
    import collections
    print('kinds fig', collections.Counter(m.read(0x1bcfa18 + 140 * i + 134, 1)[0] for i in range(nf)), 'mod', collections.Counter(m.read(0x1bf4620 + 92 * i + 85, 1)[0] for i in range(nm)))
    for k in (0, 1):
        r = m.call(0x3e8880, k, check=False); print('sun', k, r.stop, r.n, 'written', m.r32(0x1bc9bd4 + 4 * (4 * k + 33))); m.reset()
    for k in range(4):
        for ty in (1, 6, 8, 11, 15):
            r = m.call(0x3e8d48, m.r32(0xe0be58) + 0x1000, k, ty, check=False); print('cam', k, ty, r.stop, r.n, 'written', m.r32(0x1bc9bd4 + 4 * (3 * k + 41)), end=' | '); m.reset()
        print()
    m.close()
