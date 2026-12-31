"""Puts own code into the unused third program segment of the EBOOT ELF.
as module: add(elf bytes, address, blob) -> new elf bytes (segment 2, readable and executable, 64 KB pages)
as program: seg.py in.elf out.elf [address] [KB] : test build - two functions that run once per picture and once per server frame take their first instruction from the new segment"""
import struct
FLAGS = 0x00400005            # the same as the program text
def add(f, va, blob, idx=2):
    f = bytearray(f); ph = struct.unpack_from('>Q', f, 32)[0] + 56 * idx; t, fl, off, v, p, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, ph); assert t == 1 and fs == ms == 0, 'segment is in use'; assert va % 0x10000 == 0
    o = (len(f) + 0xffff) & ~0xffff; blob = bytes(blob) + bytes(-len(blob) % 16); f += bytes(o - len(f)) + blob; struct.pack_into('>IIQQQQQQ', f, ph, 1, FLAGS, o, va, va, len(blob), len(blob), 0x10000); return bytes(f)
def off(f, a):
    n = struct.unpack_from('>H', f, 56)[0]; h = struct.unpack_from('>Q', f, 32)[0]
    for i in range(n):
        t, fl, o, v, p, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, h + 56 * i)
        if t == 1 and v <= a < v + fs: return a - v + o
def b(src, dst, link=0): d = dst - src; assert -0x2000000 <= d < 0x2000000 and not d & 3; return 0x48000000 | d & 0x3fffffc | link
if __name__ == '__main__':
    import sys
    A = sys.argv; f = bytearray(open(A[1], 'rb').read()); va = int(A[3], 16) if len(A) > 3 else 0x2d00000; kb = int(A[4]) if len(A) > 4 else 640
    blob = bytearray(kb * 1024)
    for i in range(0, len(blob), 4): struct.pack_into('>I', blob, i, 0x60000000)      # nop
    at = 0x400
    for fn in (0x16dee0, 0x328340):
        o = off(f, fn); w = struct.unpack_from('>I', f, o)[0]; assert w >> 26 not in (16, 18, 19), hex(w); struct.pack_into('>2I', blob, at, w, b(va + at + 4, fn + 4)); struct.pack_into('>I', f, o, b(fn, va + at)); print('%x: %08x -> Sprung nach %x' % (fn, w, va + at)); at += 0x40000
    open(A[2], 'wb').write(add(f, va, blob)); print('Abschnitt %x, %d KB' % (va, kb))
