"""Moves the SPE programs that lie directly in front of my own code (d15580..dc3600) into the unused third segment: their old place becomes room for program code within the reach of every branch.
as module: move(elf bytes) -> (new elf bytes, first free address, end)
as program: move.py in.elf out.elf : test build, two functions (once per picture, once per server frame) take their first instruction from the freed room"""
import sys, struct, hashlib; sys.path.insert(0, '@BO3@/src/layout'); from seg import *
LO, HI, NEW = 0xd15580, 0xdc3600, 0x2ca0000; DELTA = NEW - (LO & ~0xffff)
IMG = {0xd15580: [(0x28106c, 0x281084)], 0xd2f780: [(0x43e410, 0x43e428)], 0xd46280: [(0x43e440, 0x43e458)], 0xd5ee80: [(0x43e470, 0x43e488)], 0xd77300: [(0x43e614, 0x43e62c)], 0xd8b000: [(0x198af4, 0x198afc), (0x19943c, 0x199444)], 0xda5280: [(0xe6b50, 0xe6b68)]}
def move(f, HI=HI):
    """HI: only the programs below this address (0xd2f780 = the first one, 104 KB)"""
    f = bytearray(f); blob = bytes(LO & 0xffff) + bytes(f[off(f, LO):off(f, LO) + HI - LO]); assert HI in IMG or HI == globals()['HI']
    for a, L in IMG.items():
        if a >= HI: continue
        for h, l in L:
            wh = struct.unpack_from('>I', f, off(f, h))[0]; wl = struct.unpack_from('>I', f, off(f, l))[0]; r = wh >> 21 & 31
            assert wh >> 16 & 0xfc1f == 0x3c00 and wl >> 26 in (12, 14) and wl >> 21 & 31 == wl >> 16 & 31 == r, (hex(h), hex(wh), hex(wl))
            assert ((wh & 0xffff) << 16) + ((wl & 0xffff ^ 0x8000) - 0x8000) == a, hex(a)
            struct.pack_into('>I', f, off(f, h), wh + (DELTA >> 16))
    f[off(f, LO):off(f, LO) + HI - LO] = struct.pack('>I', 0x7fe00008) * ((HI - LO) // 4)      # trap: nobody may run into an empty place
    return add(f, NEW, blob), LO, HI
if __name__ == '__main__':
    A = sys.argv; f, lo, hi = move(open(A[1], 'rb').read()); f = bytearray(f); at = lo + 0x80
    for fn in (0x16dee0, 0x328340):
        w = struct.unpack_from('>I', f, off(f, fn))[0]; assert w >> 26 not in (16, 18, 19), hex(w); struct.pack_into('>2I', f, off(f, at), w, b(at + 4, fn + 4)); struct.pack_into('>I', f, off(f, fn), b(fn, at)); print('%x: %08x laeuft ueber %x' % (fn, w, at)); at += 0x50000
    open(A[2], 'wb').write(f); print('verschoben: %x..%x -> %x (%d KB)' % (lo, hi, lo + DELTA, (hi - lo) >> 10))
