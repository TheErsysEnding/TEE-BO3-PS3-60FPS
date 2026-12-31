"""system calls and imported functions the main thread uses in one picture (interpreter), by caller chain"""
import sys, collections; from base import *
sys.stdout.reconfigure(encoding='utf8', errors='replace')
snap = sys.argv[1]; m = mk(snap, 'main'); C = collections.Counter()
def chain(m, n=6):
    a = m.regs.r[1] & 0xffffffff; q = []
    for i in range(n):
        a = m.r32(a + 4)
        if not a or a >= 0xe0000000: break
        x = m.r32(a + 20)
        q.append('%x' % m.fn(x - 4) if 0x10000 <= x < 0xdd0000 else '%x?' % x)
    return ' < '.join(q)
old = dict(m.hooks)
def mkh(name, prev):
    def h(m):
        C[(name, '%x' % (m.regs.lr & 0xffffffff), chain(m))] += 1
        return 'original'
    return h
# imports: hook on the stub's first instruction (16 bytes in front of the answering hook)
for n, h in list(m._imp.items()):
    m.hook(h - 16, py=mkh(n, None), args=0, log=False, name=None)
SY = collections.Counter()
import re
sc = {}
for nr in (43, 141, 85, 86, 87, 90, 92, 93, 94, 102, 104, 107, 108, 114, 130, 131, 133, 138, 145):
    def f(nr=nr):
        def g(m): SY[(nr, '%x' % (m.regs.pc & 0xffffffff), '%x' % (m.regs.lr & 0xffffffff), chain(m))] += 1; return 0
        return g
    m.syscall(nr, py=f(), args=0, log=False)
r = go(m, 'main', snap); print(snap, r.n, m.where(r)[:80]); print('imports', sum(C.values()), 'syscalls', sum(SY.values()))
for k, n in C.most_common(70): print('%4d %s' % (n, ' '.join(k)))
print('--- syscalls')
for k, n in SY.most_common(60): print('%4d %s' % (n, ' '.join(map(str, k))))
