"""tabfn.py from to: words of the main program; words that are function descriptors are shown with their function"""
import sys, struct
sys.argv, A = ['x'], sys.argv[1:]
b = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); hdr = struct.unpack_from('>16xHHIQQQIHHHHHH', b, 0); ph = hdr[4]; seg = []
for i in range(hdr[9]):
    t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', b, ph + 56 * i)
    if t == 1: seg.append((off, va, fs))
def u(a):
    for of, va, fs in seg:
        if va <= a < va + fs: return struct.unpack_from('>I', b, of + a - va)[0]
    return 0
for a in range(int(A[0], 16), int(A[1], 16), 4):
    w = u(a); print('%x %08x %s' % (a, w, ('-> fn %x' % u(w)) if 0xdc0000 <= w < 0xe10000 and 0x10000 <= u(w) < 0xa00000 else ''))
