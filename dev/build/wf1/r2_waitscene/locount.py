"""locount.py snap: calls of the asset search, the quit check and the display scripts in one picture of the main thread"""
import sys, collections; from pic import *
for s in sys.argv[1:]:
    m = pic(s); C = collections.Counter(); L = collections.Counter(); F = {0x57086c: 'Localize(Lua)', 0x5ff144: 'localize', 0x246b28: 'DB_Find', 0x58ef80: 'quit check', 0x5d7338: '5d7338', 0x5d60e0: 'sleep', 0x24462c: 'hash', 0x57e090: 'model call', 0x795258: 'event', 0x4597d8: 'lua call', 0xa3a5b4: 'cellSysutilCheckCallback'}
    def mk(a):
        def f(mm):
            C[F[a]] += 1; r = mm.regs.r; lr = mm.regs.lr
            if a == 0x246b28: L['%d %s from %x' % (r[4], mm.read(r[5] & 0xffffffff, 60).split(b'\0')[0], lr)] += 1
            elif a == 0x58ef80: L['quit from %x' % lr] += 1
            return 'original'
        return f
    for a in F: m.hook(a, py=mk(a), log=False)
    r = go(m); print(s, m.where(r)[:80], r.n, dict(C))
    for k, v in L.most_common(40): print('   ', v, k)
    m.close()
