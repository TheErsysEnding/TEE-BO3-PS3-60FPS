"""dumpc.py rec addr n: command words from an address, decoded method headers"""
import sys; from lib import *
m = sm.M(sys.argv[1]); a = int(sys.argv[2], 16); n = int(sys.argv[3], 0); i = 0
W = m.arr(a, n, '>u4')
while i < n:
    w = int(W[i]); at = a + 4 * i
    if w & 0xa0030003 == 0: c = w >> 18 & 0x7ff; me = w & 0x3fffc; print('%x: %08x  %s%x n %d  %s' % (at, w, '*' if w & 0x40000000 else '', me & 0xffff, c, ' '.join('%08x' % x for x in W[i + 1:i + 1 + min(c, 12)]))); i += c + 1
    else: print('%x: %08x  %s' % (at, w, 'jump' if w >> 29 == 1 else 'call' if w & 3 == 2 else 'ret' if w == 0x20000 else '?')); i += 1
    if w == 0x20000: break
