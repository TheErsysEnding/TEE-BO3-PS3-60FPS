"""look2.py: fixed pixel programs of the post-processing out of the chip memory in the recording; compares the patched programs of hf0/hf1 (numbers)"""
import sys, struct; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
from fpdis import dec
from cmdscan import Mem
m = Mem('hf0')
def rd(m, a, n):
    for b, l, x in m.R:
        if b <= a < b + len(x): return x[a - b:a - b + n]
for off in (0x31dbc00, 0x31dbe00, 0x31dbf80, 0x31dbe80, 0x31dc980):
    b = rd(m, 0xc0000000 + off, 0x800); L, K, R = dec(b); print('==', hex(off), len(L), 'instr', K, 'const', sorted(R)); print('\n'.join(L))
