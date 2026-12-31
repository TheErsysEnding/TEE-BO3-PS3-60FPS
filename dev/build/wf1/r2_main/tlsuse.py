"""tlsuse.py ea [ea ...] : instructions that use the thread memory r13+x of the main thread (r13 = 10007060) at these addresses"""
import sys; sys.path.insert(0, '@BO3@/src'); from xref import W, B; from strref import own
N = {12: 'addic', 14: 'addi', 32: 'lwz', 34: 'lbz', 36: 'stw', 38: 'stb', 40: 'lhz', 44: 'sth', 48: 'lfs', 50: 'lfd', 52: 'stfs', 54: 'stfd', 58: 'ld', 62: 'std'}
A = {(int(x, 16) - 0x10007060) & 0xffff: x for x in sys.argv[1:]}
for i, w in enumerate(W):
    if (w >> 16 & 31) == 13 and w >> 26 in N:
        o = w & 0xffff; o = o & ~3 if w >> 26 in (58, 62) else o
        if o in A: print('%x in %x  %s r%d, %s' % (B + 4 * i, own(B + 4 * i) or 0, N[w >> 26], w >> 21 & 31, A[o]))
