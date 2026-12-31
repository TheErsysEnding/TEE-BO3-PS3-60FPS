"""callers.py addr...: bl/b to an address and function descriptors that hold it (main program zm_all10.elf)"""
import sys, struct, numpy as np
b = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); W = np.frombuffer(b[:len(b) & ~3], '>u4').astype(np.int64)
hdr = struct.unpack_from('>16xHHIQQQIHHHHHH', b, 0); ph = hdr[4]; seg = []
for i in range(hdr[9]):
    t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', b, ph + 56 * i)
    if t == 1: seg.append((off, va, fs))
v = lambda o: next((va + o - of for of, va, fs in seg if of <= o < of + fs), None)
op = W >> 26; I = np.nonzero(op == 18)[0]; li = W[I] & 0x3fffffc; li = np.where(li & 0x2000000, li - 0x4000000, li); src = 0x10000 + 4 * I; tg = src + li
for a in sys.argv[1:]:
    a = int(a, 16); k = np.nonzero(tg == a)[0]; print('%x called from' % a, ['%x%s' % (src[i], '' if W[I[i]] & 1 else ' (b)') for i in k if src[i] < 0xa00000][:40])
    d = np.nonzero(W == a)[0]; D = [v(int(4 * i)) for i in d]; print('   word in memory at', ['%x' % x for x in D if x])
    for x in D:
        if x:
            e = np.nonzero(W == x)[0]; print('     descriptor %x named at' % x, ['%x' % (v(int(4 * i)) or 0) for i in e][:20])
