"""chunks.py: how wide are the corner numbers inside pieces of the index lists (needed for the size of the work memory)"""
from lib import *
import collections
def idx(d):
    G = d.G; a = G.get(0x181c, 0); t = G.get(0x1820, 0); n = sum(c for f, c in d.R); f0 = d.R[0][0]
    ea = (a + 0x30000000 if t & 1 else a + 0xc0000000) + 2 * f0
    return d.m.arr(ea, n, '>u2'), t
