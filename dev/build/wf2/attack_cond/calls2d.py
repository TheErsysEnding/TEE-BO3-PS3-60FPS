"""calls2d.py: call tree (3 deep) of every command function of the 2D list; marks the functions that touch the stencil, the clear, the targets or the depth memory"""
import struct
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
T = [int(x, 16) for x in '3cbfa0 3cc088 3ca96c 3ca980 3ca8dc 3cc15c 3cc1cc 3cc238 3c8f6c 3c8ffc 3c91e8 3c9470 3c9690 3c9948 3ca290 3ccb10 3ccd54 3ca994 3ca9a8 3cb144 3cb198 3cb478 3cb958 3cbee4 3c2428 3c9b78 3ca0e8 3ca274 3ccdc0 3ca530 3ca868'.split()]
STOP = {0x3c1f0c: 'STENCIL-LEVEL', 0x427c74: 'stencil of the material', 0x427510: 'CLEAR', 0x427994: 'CLEAR2', 0x426ffc: 'TARGET', 0x426fc0: 'TARGET0', 0x426d14: 'VIEWPORT', 0x425910: 'state1', 0x425580: 'state0', 0x421110: 'TECHNIQUE', 0x3dbbe0: 'MATERIAL', 0x3db9a8: 'FLUSH', 0x3dbc74: 'flushif', 0x3db670: 'draw'}
def fn(a):
    # function from a to its first blr that is followed by a new start (or by padding)
    o = []; e = a
    while True:
        x = w(e)
        if x == 0x4e800020 or (x >> 26 == 18 and not x & 1 and not a <= e + ((x & 0x3fffffc) - ((x & 0x2000000) << 1)) < e + 0x4000):
            n = w(e + 4)
            if n >> 16 == 0xf821 or n in (0, 0x60000000) or n >> 26 in (15,) or n >> 16 in (0x8063, 0x8083): break
        if x >> 26 == 18 and x & 1: o.append((e, e + ((x & 0x3fffffc) - ((x & 0x2000000) << 1))))
        e += 4
        if e - a > 0x3000: break
    return o, e
seen = {}
def tree(a, d, path=()):
    r = []
    if a in STOP: return [STOP[a]]
    if d == 0 or a in path or not 0x10200 <= a < 0xf00000: return []
    if a not in seen: seen[a] = fn(a)[0]
    for e, t in seen[a]:
        r += tree(t, d - 1, path + (a,))
    return r
for i, a in enumerate(T):
    c, e = fn(a); r = tree(a, 5); u = []
    for x in r:
        if x not in u: u.append(x)
    print('%2d %x..%x' % (i + 1, a, e), ' '.join(sorted({'%x' % t for _, t in c})), '|', ' '.join(u))
