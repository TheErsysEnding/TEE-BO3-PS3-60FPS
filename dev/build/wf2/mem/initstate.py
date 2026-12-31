"""initstate.py rec: looks for the commands that set the start state of the chip (written once by the library when the game starts) in the recorded main memory and in the executable"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
m = Mem(sys.argv[1]); W = {0x1450: 'PERFORMANCE_PARAMS', 0x1ea4: 'ZCULL_CONTROL0', 0x1d80: 'SURFACE_COMPRESSION', 0x1fe0: 'REDUCE_DST_COLOR', 0x1fe8: 'NO_PARANOID_TEX', 0x1fec: 'SHADER_PACKER', 0xb00: 'TEXTURE_CONTROL2', 0x1d84: 'ZCULL_EN', 0x1d78: 'ZMIN_MAX', 0x1e94: 'TRANSFORM_EXEC_MODE', 0x3c0: 'ANISO_SPREAD', 0x1454: 'FLAT_SHADE_OP', 0x234: 'INVALIDATE_ZCULL', 0x1438: 'CLEAR_ZCULL', 0x1fc4: 'ATTRIB_COLOR', 0x1d64: 'CONST_LIMITS', 0x1ef8: 'TIMEOUT'}
exe = open('@BO3@/build/patch/zm_all10.elf', 'rb').read()
for x, n in W.items():
    for c in (1, 2, 3, 4, 16):
        pat = struct.pack('>I', c << 18 | x)
        for pat, f in ((pat, ''), (struct.pack('>I', c << 18 | x | 0x40000000), 'NI ')):
            L = []
            for b, l, o in m.R:
                if b >= 0xc0000000: continue
                k = m.d.find(pat, o, min(o + l, o + 0x9300000))
                while k >= 0 and len(L) < 4000:
                    if not (k - o) & 3: L.append(b + k - o)
                    k = m.d.find(pat, k + 1, o + l)
            E = []; k = exe.find(pat)
            while k >= 0:
                if not k & 3: E.append(k + 0x10000)
                k = exe.find(pat, k + 1)
            if L or E: print('%04x %-20s x%-2d %smemory %d: %s | executable %d: %s' % (x, n, c, f, len(L), ' '.join('%x[%s]' % (a, ' '.join('%x' % v for v in m.words(a + 4, min(c, 3)))) for a in L[:7]), len(E), ' '.join('%x[%s]' % (a, exe[a - 0x10000 + 4:a - 0x10000 + 12].hex(' ', 4)) for a in E[:6])))
