"""Code places that build the address of a string or data word: strref.py addr [addr ...]"""
import sys, bisect; sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
e = Elf('@BO3@/input/EBOOT.elf'); own = lambda a: e.starts[bisect.bisect_right(e.starts, a) - 1]
def refs(D):
    hi, lo = (D + 0x8000) >> 16, D & 0xffff; r = []
    for i, x in enumerate(e.W):
        if x & 0xffff == lo and x >> 26 in (12, 13, 14, 24, 32, 34, 36, 38, 40, 44, 48):
            ra = x >> 16 & 31; ok = x >> 26 == 24 and x >> 21 & 31
            for y in reversed(e.W[max(0, i - 40):i]):
                if y >> 26 == 15 and y >> 21 & 31 == (ok or ra) and y >> 16 & 31 == 0:
                    if y & 0xffff == ((D >> 16) if x >> 26 == 24 else hi): r.append(e.B + 4 * i)
                    break
    return r
def ptrs(t):
    import struct
    d = struct.pack('>I', t); p = e.f.find(d); r = []
    while p >= 0:
        for q in e.ph[:2]:
            if q[2] <= p < q[2] + q[5] and p % 4 == 0: r.append(p - q[2] + q[3])
        p = e.f.find(d, p + 1)
    return r
if __name__ == '__main__':
    for s in sys.argv[1:]:
        D = int(s, 16); print(hex(D), 'Code', [(hex(a), hex(own(a))) for a in refs(D)][:12], 'Zeiger', [hex(x) for x in ptrs(D)][:8])
