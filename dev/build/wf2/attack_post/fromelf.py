"""takes the stubs out of a finished program (ELF of the patch): code, addresses and work memory as they really are there"""
import struct
def load(path):
    D = open(path, 'rb').read(); ph = struct.unpack_from('>Q', D, 32)[0]; n = struct.unpack_from('>H', D, 56)[0]; S = [struct.unpack_from('>IIQQQQQQ', D, ph + 56 * i) for i in range(n)]
    def rd(a, k):
        for t, f, o, v, p, fs, ms, al in S:
            if t == 1 and v <= a and a + k <= v + fs: return D[o + a - v:o + a - v + k]
    def u(a): return struct.unpack('>I', rd(a, 4))[0]
    def tgt(a): w = u(a); assert w >> 26 == 18 and w & 3 == 1, '%x: %08x is no bl' % (a, w); d = w & 0x3fffffc; return a + (d - (1 << 26) if d & 0x2000000 else d)
    sx = lambda v: (v & 0xffff) - ((v & 0x8000) << 1); R = {}; c = tgt(0x3d488c); code = rd(c, 468); w = struct.unpack('>%dI' % (len(code) // 4), code); i = [k for k, x in enumerate(w) if x >> 16 == 0x3d60][0]; assert w[i + 1] >> 16 == 0x396b
    R['cube'] = (c, (w[i] << 16) + sx(w[i + 1]) & 0xffffffff, code); f = tgt(0x3cdcf4); code = rd(f, 0x1000); k = code.index(struct.pack('>2I', 0x1987148, 0x0f440200)); size = max(struct.unpack_from('>I', code, k + 64 * r + 32)[0] + 4 * struct.unpack_from('>I', code, k + 64 * r + 36)[0] for r in range(4)); code = code[:k + size]
    w = struct.unpack('>%dI' % (len(code) // 4), code); i = [q for q, x in enumerate(w) if x >> 16 == 0x3fc0][0]; assert w[i + 1] >> 16 == 0x3bde
    R['fixp'] = (f, (w[i] << 16) + sx(w[i + 1]) & 0xffffffff, code, {'fix_fz': f, 'fix_cc': tgt(0x3d5904), 'fix_cn': tgt(0x3d5a50), 'fix_fx': tgt(0x3d5ccc), 'fix_tab': f + k}); return R
