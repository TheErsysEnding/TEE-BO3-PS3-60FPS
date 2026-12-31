"""calls.py snap: call stack of the main thread at the HUD calls (who is above), and all functions that the HUD calls run (with thread questions)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
S = Sim(sys.argv[1], T35, order='lazy', skip=[]); m = S.m; st = {'in': 0}; FN = collections.Counter(); TH = collections.Counter()
def hud(fn):
    def h(m):
        if st['in']: return 'original'
        print('%x called by' % fn, ' < '.join('%x' % x for x in m.chain(m.regs)[:12]) if hasattr(m, 'chain') else ''); st['in'] = 1; keep = m.regs.copy(); m.option('mode', 1); m.clearprofile(); r = m.call(fn, keep.r[3]); p = m.profile(); m.option('mode', 0)
        for f, n, c, q, calls, i, y in p.functions(): FN[f] += n
        st['in'] = 0; m.regs = keep; return r.r3
    m.hook(fn, py=h)
for f in (0x53e8f8, 0x53deb4, 0x53d948): hud(f)
def th(name):
    def h(m):
        if st['in']: TH[name, '%x' % (m.regs.lr & 0xffffffff)] += 1
        return 'original'
    return h
m.hook(0x5d7610, py=lambda m: (th('5d7610')(m), 1)[1])
def end(m): raise SystemExit
m.hook(0x1e3ea4, py=end)
try: S.picture()
except SystemExit: pass
print('thread questions', dict(TH)); print(len(FN), 'functions:', ' '.join('%x' % f for f in sorted(FN)))
import pickle; pickle.dump(sorted(FN), open(D + 'sim/out/hudfn_%s.pkl' % sys.argv[1], 'wb'))
