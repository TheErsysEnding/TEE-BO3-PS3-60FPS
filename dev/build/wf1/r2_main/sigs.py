"""how often the main thread wants to wake the helper in one picture: calls of p5 (dc3b84) by call site chain, value of the counter of sleepers in the snapshot"""
import sys, collections; from base import *
sys.stdout.reconfigure(encoding='utf8', errors='replace')
for snap in ('r20c', 'fire'):
    m = mk(snap, 'main'); C = collections.Counter(); print('sleepers', m.r32(0xe46710), 'polling flag', hex(m.r32(0xe4670c)))
    def g(m):
        r1 = m.regs.r[1] & 0xffffffff; q = []; a = r1
        for i in range(5):
            a = m.r32(a + 4)
            if not a: break
            q.append('%x' % m.fn(m.r32(a + 20) - 4))
        C[('%x' % (m.regs.lr & 0xffffffff), ' < '.join(q))] += 1; return 'original'
    m.hook(0xdc3b84, py=g, args=0, log=False); m.unhook(0x192ec) if 0x192ec in m.hooks else None
    m.hook(0x61e640, ret=None, args=1, name='jobwait2')
    r = go(m, 'main', snap, limit=3 * 10 ** 7); print(snap, r.n, m.where(r)[:80], 'signals', sum(C.values()))
    for (lr, q), n in C.most_common(40): print('%4d  %s  %s' % (n, lr, q))
