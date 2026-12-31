"""lists_stat.py snap : the list builders 3e8880 (sun shadows) and 3e8d48 (camera) with real data: all jobs run in the simulation; how many entries, surfaces, instructions, time by the model"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_main/sim'); from sim import *
snap = sys.argv[1] if len(sys.argv) > 1 else 'fire'; S = Sim(snap, T35, order='lazy', skip=[]); m = S.m; m.costs('game'); m.option('mode', 2); MS = 3192e3; out = []
def h(fn):
    st = [0]
    def f(m):
        if st[0]: return 'original'
        st[0] = 1; k = m.regs.copy(); r = m.regs.r; a = [r[i] & 0xffffffff for i in (3, 4, 5)]; v = a[0] + 1 if fn == 0x3e8880 else a[1] + 3
        nd, nm, ny = m.r32(0x1bcfa14), m.r32(0x1bf461c), m.r32(0x1c23228); vd = m.read(0x1bf2a18 + v * 1024, max(nd, 1)); vm = m.read(0x1c0b620 + v * 1024, max(nm, 1)); bit = 1
        ed = [i for i in range(nd) if vd[i] & 1]; em = [i for i in range(nm) if vm[i] & 1]; xm = collections.Counter(m.r32(0x1bf4620 + 92 * i + 4) for i in em); m.clearprofile(); q = m.call(fn, *a, check=False); p = m.profile().functions(); st[0] = 0; m.regs = k
        ix = (v + 32) if fn == 0x3e8880 else 0; tab = 4 * (a[0] + 33 if fn == 0x3e8880 else a[1] * 3 + 41); n = m.r32(0x1bc9bd4 + tab)
        print('%x(%s) view %d: figures %d of %d, models %d of %d (%d kinds), dynamic %d, list %d surfaces, %d instructions, %.3f ms: %s' % (fn, ' '.join('%x' % x for x in a), v, len(ed), nd, len(em), nm, len(xm), ny, n, q.n, sum(x[2] for x in p) / MS, ' '.join('%x %.3f/%d' % (x[0], x[2] / MS, x[4]) for x in p[:9]))); return q.r3
    return f
m.hook(0x3e8880, py=h(0x3e8880), args=0, log=False); m.hook(0x3e8d48, py=h(0x3e8d48), args=0, log=False); r = S.picture(); print(snap, r.n, m.where(r)[:120])
