import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
m = ppcrun.Machine(T35, snap='@BO3@/logs/snap/fire')
print('e36310..', ' '.join('%x' % x for x in m.r32(0xe36300, 16)))
# HUD stack need: exact depth of each function
for sn in ('fire', 'r20c'):
    import pickle
    SEG, sp = pickle.load(open(D + 'sim/out/hud_%s.pkl' % sn, 'rb'))
m.close()
# exact sp at entry of the HUD functions
S = Sim('fire', T35, order='lazy', skip=[]); m = S.m; st = {}
def hud(fn):
    def h(m):
        if fn in st: return 'original'
        st[fn] = 1; keep = m.regs.copy(); sp = m.regs.r[1] & 0xffffffff
        lo = sp - 0x20000; pat = b'\xa7\x5c\x33\x91' * (0x20000 // 4 - 64)
        old = m.read(lo, len(pat)); m.write(lo, pat); r = m.call(fn, keep.r[3]); new = m.read(lo, len(pat)); i = 0
        while new[i:i+4] == b'\xa7\x5c\x33\x91': i += 4
        print('%x: sp %x, lowest byte %x, depth %x' % (fn, sp, lo + i, sp - lo - i)); m.regs = keep; return r.r3
    m.hook(fn, py=h)
for f in (0x53e8f8, 0x53deb4, 0x53d948, 0xd1288): hud(f)
def end(m): raise SystemExit
m.hook(0x1e3ea4, py=end)
try: S.picture()
except SystemExit: pass
