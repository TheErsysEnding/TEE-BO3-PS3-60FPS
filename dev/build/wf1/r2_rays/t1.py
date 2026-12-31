import sys, time; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *
snap = sys.argv[1]; who = sys.argv[2]; F = [int(x, 16) for x in sys.argv[3:]]
t = time.time(); m = rig(snap, who); print('machine', time.time() - t)
import collections; C = collections.Counter(); 
def mk(f):
    def h(mm): C[f] += 1; return 'original'
    return h
for f in F: m.hook(f, py=mk(f), args=0)
t = time.time(); r = run(m, who); print(m.where(r)[:100], r.n, 'instructions', time.time() - t)
for f in F: print('%x %d' % (f, C[f]))
m.close()
