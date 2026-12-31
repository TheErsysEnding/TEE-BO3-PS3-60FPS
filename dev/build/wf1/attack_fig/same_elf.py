"""same_elf.py lo hi ... : words that differ between the ELFs zm_all10 (version 19), zm_t35s, zm_t36s in the given ranges"""
import struct, sys
class Elf:
    def __init__(s, p):
        s.f = open(p, 'rb'); h = s.f.read(64); s.ph = []; o = struct.unpack_from('>Q', h, 32)[0]; n = struct.unpack_from('>H', h, 56)[0]
        for i in range(n):
            s.f.seek(o + 56 * i); p_ = struct.unpack('>IIQQQQQQ', s.f.read(56))
            if p_[0] == 1: s.ph.append((p_[3], p_[2], p_[5]))
    def read(s, a, n):
        for v, o, z in s.ph:
            if v <= a and a + n <= v + z: s.f.seek(o + a - v); return s.f.read(n)
        return None
if __name__ == '__main__':
    E = {k: Elf('@BO3@/build/patch/%s.elf' % k) for k in ('zm_all10', 'zm_t35s', 'zm_t36s')}; A = [int(x, 16) for x in sys.argv[1:]]
    for lo, hi in zip(A[::2], A[1::2]):
        b = {k: e.read(lo, hi - lo) for k, e in E.items()}
        for k in ('zm_t35s', 'zm_t36s'):
            if b[k] is None or b['zm_all10'] is None: print('%x..%x %s not in file' % (lo, hi, k)); continue
            d = [(lo + i, b['zm_all10'][i:i + 4].hex(), b[k][i:i + 4].hex()) for i in range(0, hi - lo, 4) if b['zm_all10'][i:i + 4] != b[k][i:i + 4]]; print('%x..%x all10 / %s: %d words differ %s' % (lo, hi, k, len(d), [('%x' % a, x, y) for a, x, y in d[:12]]))
