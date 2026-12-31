"""whocalls.py snap fn[,fn] [n]: from where the functions are called in one picture of main (counts by return address), and their cost"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own
snap = A[0]; m = rig(snap, 'main'); m.option('cleanstack', 1); C = collections.defaultdict(collections.Counter)
def mkh(f):
    def h(mm): C[f][mm.regs.lr & 0xffffffff] += 1; return 'original'
    return h
for f in A[1].split(','): m.hook(int(f, 16), py=mkh(f))
run(m, 'main')
for f, c in C.items(): print(f, sum(c.values()), 'calls:', '  '.join('%x (%s) %d' % (a - 4, m.name(a).split('+')[0], n) for a, n in c.most_common(16)))
m.close()
