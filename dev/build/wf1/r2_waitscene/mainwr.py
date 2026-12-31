"""mainwr.py snap: all words main (and the physics jobs) write and read in one picture, phase 1 before the first figure job, 2 while figure jobs may run, 3 behind the last wait for them -> mainwr_<snap>.npy"""
import sys; from phase import *
for s in sys.argv[1:]:
    m = pic(s, nuge=1); st = {'n': 0}; m.option('track', 1); m.option('log', 1); m.option('phase', 0)
    def job(mm):
        if (mm.regs.r[3] & 0xffffffff) == 0xdff1a0 and not st['n']: mm.option('phase', 1)
        if (mm.regs.r[3] & 0xffffffff) == 0xdff1a0: st['n'] += 1; st['last'] = mm.regs.lr & 0xffffffff
        return 'original'
    m.hook(0xd20100, py=job, log=False); r = go(m); L = m.log(); print(s, m.where(r)[:100], r.n, 'instructions, figure jobs', st, 'records', len(L)); np.save(H + 'mainwr_%s.npy' % s, L); m.close()
