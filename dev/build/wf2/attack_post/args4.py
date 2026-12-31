"""args4.py: arguments (constants and textures) of the techniques of the four programs, and the corner program's text"""
import sys; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/fpload', '@BO3@/src']
from snapmem import Snap
S = Snap('r20c'); u = S.u32
for n, p in (('fz', 0x1987148), ('cc', 0x198723c), ('cn', 0x1987244), ('fx', 0x1987140), ('fx2', 0x1987150)):
    m = u(p); t = u(u(m + 24) + 20); e = u(t + 16); v = u(t + 12); k = S.rd(t + 20, 4); a = u(t + 8 + 36); print('==', n, 'technique %x' % t, S.cs(u(t), 60), 'flags/passes %08x' % u(t + 4), 'pass', ['%08x' % u(t + 8 + 4 * i) for i in range(10)], 'counts', list(k), 'vertex program entry %x' % v, S.cs(u(v), 60))
    print('   head', S.rd(u(e + 4), 32).hex(), 'entry', S.rd(e, 16).hex())
    for i in range(sum(k)):
        b = S.rd(a + 8 * i, 8); print('   arg', b.hex(), 'type', b[0], 'pixel' if b[1] else 'vertex', 'number', b[2] << 8 | b[3], 'engine', b[4] << 8 | b[5], 'row', b[6], 'rows', b[7])
for n in (17,): print('constant', n, [hex(x) for x in S.words(0x195b7f0 + 2048 + 16 * n, 4)], S.words(0x195b7f0 + 2048 + 16 * n, 4).astype('>u4').tobytes().hex(), __import__('struct').unpack('>4f', S.rd(0x195b7f0 + 2048 + 16 * n, 16)))
