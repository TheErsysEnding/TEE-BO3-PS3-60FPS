"""tile_test.py: offline check of c/tile.S with the PPE interpreter: which arguments does the game itself give to cellGcmSetTileInfo / cellGcmBindTile / cellGcmBindZcull, and does tile() give the same"""
import sys, struct; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); L = []
def note(n, k):
    def f(m):
        L.append((n,) + tuple(int(m.regs.r[i]) & 0xffffffff for i in range(3, 3 + k))); return 0
    return f
m.hook(0xa3a034, py=note('SetTileInfo', 8)); m.hook(0xa39df4, py=note('BindTile', 1)); m.hook(0xa39f34, py=note('BindZcull', 8))
TAB = {i: m.read(0xe0be80 + 16 * i, 16) for i in range(15)}
pit = {0x1000: 0x1000, 0xf00: 0x1000, 0x1400: 0x1400}
P = [0x200, 0x300, 0x400, 0x500, 0x600, 0x700, 0x800, 0xa00, 0xc00, 0xd00, 0xe00, 0x1000, 0x1400, 0x1800, 0x1a00, 0x1c00, 0x2000, 0x2800, 0x3000, 0x3400, 0x3800, 0x4000, 0x5000, 0x6000, 0x6800, 0x7000, 0x8000, 0xa000, 0xc000, 0xd000, 0xe000, 0x10000]
m.hook(0xa39cd4, py=lambda m: next((p for p in P if p >= (int(m.regs.r[3]) & 0xffffffff)), 0))         # cellGcmGetTiledPitchSize
r = None
for a in range(0x41308c, 0x41308c + 4, 4):
    try: r = m.call(0x41308c, 0, 0, 0)
    except Exception as e: print('game function stopped:', str(e)[:300])
G = list(L); print('the game itself:'); [print('  ', n, ' '.join('%x' % x for x in a)) for n, *a in G]
same = [i for i in range(15) if m.read(0xe0be80 + 16 * i, 16) == TAB[i]]; print('regions with the same table entry as in the running game:', same)
m.reset(); L.clear(); code = open('@BO3@/build/wf2/mem/c/tile.bin', 'rb').read(); m.write(0xd40000, code)
T = {a[0]: a for n, *a in G if n == 'SetTileInfo'}
for i, a in T.items():
    L.clear(); r = m.call(0xd40000, i, a[5], a[7], a[6]); ok = L == [('SetTileInfo',) + tuple(a), ('BindTile', i)]; print('region', i, 'tile(%d, %d, %d, %d)' % (i, a[5], a[7], a[6]), 'same arguments' if ok else ('DIFFERENT', L), 'r3', hex(r.r3), 'registers kept' if not r.abi else r.abi)
print('memory changed:', len([1 for q in m.changed() if not 0xd40000 <= q[0] < 0xd40100]))
print('words:', ' '.join('%x' % x for x in struct.unpack('>%dI' % (len(code) // 4), code)))
