"""refs.py addr [addr...] : code of the main program that builds this address with lis + offset (also through a base within 0x200)"""
import sys, numpy as np
E = np.memmap('@BO3@/build/patch/zm_all10.elf', np.uint8, 'r'); w = np.frombuffer(E[:0x9f0000].tobytes(), '>u4').astype(np.int64)
N = {12: 'addic', 14: 'addi', 32: 'lwz', 34: 'lbz', 36: 'stw', 38: 'stb', 40: 'lhz', 44: 'sth', 48: 'lfs', 52: 'stfs', 24: 'ori', 50: 'lfd', 58: 'ld', 62: 'std', 33: 'lwzu', 37: 'stwu'}
T = [int(a, 16) for a in sys.argv[1:]]; L = np.nonzero((w >> 26 == 15) & ((w >> 16 & 31) == 0))[0]
for t in T:
    R = []
    for i in L:
        hi = int(w[i] & 0xffff) << 16
        if not hi - 0x8000 <= t < hi + 0x10000: continue
        r = int(w[i] >> 21 & 31)
        for j in range(i + 1, min(i + 60, len(w))):
            x = int(w[j]); o = x >> 26; im = x & 0xffff; s = im - 65536 if im & 0x8000 else im
            if o in N and o not in (24,) and (x >> 16 & 31) == r and hi + (s & ~3 if o in (58, 62) else s) == t: R.append('%x:%s' % (0x10000 + 4 * j, N[o]))
            if o in (14, 15, 12, 32, 34, 40) and (x >> 21 & 31) == r: break
    print('%x' % t, len(R), ' '.join(dict.fromkeys(R)))
