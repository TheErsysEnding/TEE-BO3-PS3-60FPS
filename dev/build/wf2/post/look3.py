import sys, struct; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
from fpdis import dec
from cmdscan import Mem
m = Mem('hf0')
def rd(m, a, n):
    for b, l, x in m.R:
        if b <= a < b + len(x): return x[a - b:a - b + n]
for off in (0x31fcf40, 0x31dcb40, 0x31dcd00, 0x31db800, 0x31db900, 0x31dba00,0x31dbb00):
    b = rd(m, 0xc0000000 + off, 0x800); L, K, R = dec(b); print('==', hex(off), len(L), 'instr', K, 'const', sorted(R)); print('\n'.join(L[:60]))
