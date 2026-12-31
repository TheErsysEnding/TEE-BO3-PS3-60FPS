"""look1.py: prints the pixel programs of the post-processing (fixed ones from the dumps, patched ones from the recording)"""
import sys, struct; sys.path.insert(0, '@BO3@/src')
from fpdis import dec
B = '@BO3@/build/'
for n in ('fp_31dbc00', 'fp_31dc980', 'fp_31c7840'):
    b = open(B + n + '.bin', 'rb').read(); L, K, R = dec(b); print('==', n, len(b), 'bytes', len(L), 'instr', K, 'const', sorted(R)); print('\n'.join(L))
sys.argv = ['x']
from cmdscan import Mem
for rec in ('hf0', 'hf1'):
    m = Mem(rec); print(rec, [(hex(a), hex(n)) for a, n, x in m.R])
    def rd(a, n):
        for b, l, x in m.R:
            if b <= a < b + len(x): return x[a - b:a - b + n]
    if rec == 'hf0':
        for off in (0x0e3d6880, 0x0e3d5f00, 0x0e3d4800):
            b = rd(0xc0000000 + off, 0x800)
            if b is None: print(hex(off), 'not recorded'); continue
            L, K, R = dec(b); print('==', hex(off), len(L), 'instr', K, 'const', sorted(R)); print('\n'.join(L))
