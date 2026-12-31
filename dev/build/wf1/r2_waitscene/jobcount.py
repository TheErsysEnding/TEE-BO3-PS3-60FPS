"""jobcount.py snap: which jobs does the main thread add in one picture (type, how many, from where), in which part of the scene"""
import sys, collections; from pic import *
s = sys.argv[1]; m = pic(s, nuge=1); C = collections.Counter(); ph = ['before']
for a, n in ((0x6753ac, 'physics'), (0x16e2d4, 'after physics'), (0x96d90, 'figures'), (0x16e7c8, 'after figures'), (0x41d668, 'drawing')): m.hook(a, py=lambda mm, n=n: (ph.__setitem__(0, n), 'original')[1], log=False)
def add(mm):
    r = mm.regs.r; lr = mm.regs.lr; C[ph[0], '%x' % (r[3] & 0xffffffff), '%x' % lr] += 1; return 'original'
for a in [int(x, 16) for x in sys.argv[2].split(',')]: m.hook(a, py=add, log=False)
r = go(m); print(s, m.where(r)[:60], sum(C.values()))
for k, v in sorted(C.items(), key=lambda x: (x[0][0], -x[1])): print('  %-14s %4d  job type %s from %s' % (k[0], v, k[1], k[2]))
m.close()
