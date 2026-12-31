"""lists_time.py snap : time by the model of the six list builders, old and new code, each in its own whole picture with all jobs"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_main/sim'); from sim import *
snap = sys.argv[1] if len(sys.argv) > 1 else 'fire'; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); import tst
CF = '@BO3@/build/wf1/r2_main/p2/live_b.json'; B, V = tst.build(CF); MS = 3192e3; R = {}
for new in (0, 1):
    S = Sim(snap, T35, order='lazy', skip=[]); m = S.m
    if new:
        for a, b in B: m.write(a, b)
        for a, w in V['3']: m.write(a, struct.pack('>I', w))
    m.costs('game'); m.option('mode', 2); L = R[new] = []
    def h(fn):
        st = [0]
        def f(m):
            if st[0]: return 'original'
            st[0] = 1; k = m.regs.copy(); a = [m.regs.r[i] & 0xffffffff for i in (3, 4, 5)]; m.clearprofile(); q = m.call(fn, *a, check=False); p = m.profile().functions(); st[0] = 0; m.regs = k
            L.append(('%x(%s)' % (fn, ' '.join('%x' % x for x in a[:1 if fn == 0x3e8880 else 3])), sum(x[2] for x in p) / MS, q.n, ' '.join('%x %.3f' % (x[0], x[2] / MS) for x in p[:7]))); return q.r3
        return f
    m.hook(0x3e8880, py=h(0x3e8880), args=0, log=False); m.hook(0x3e8d48, py=h(0x3e8d48), args=0, log=False); r = S.picture(); print(snap, new, r.n, m.where(r)[:100]); m.close()
for a, b in zip(R[0], R[1]): print('%-22s %.3f -> %.3f ms, %d -> %d instructions | %s | %s' % (a[0], a[1], b[1], a[2], b[2], a[3], b[3]))
print('sum %.3f -> %.3f ms' % (sum(x[1] for x in R[0]), sum(x[1] for x in R[1])))
