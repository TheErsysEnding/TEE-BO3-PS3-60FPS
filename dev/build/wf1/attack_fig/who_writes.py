"""who_writes.py elf snap who addr value: first instruction count after which the word stands there (binary search over the length of the run), and the call chain at that moment"""
import sys, os; A = sys.argv[1:]; sys.argv = ['x']; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, '@BO3@/build/wf1/r2_main'); import base
base.BLD = '@BO3@/build/wf1/attack_fig/bld/'; elf = '@BO3@/build/patch/%s.elf' % A[0]; m = base.mk(A[1], A[2], elf=elf); m.option('cleanstack', 1); m.keep()
for a, v in zip(A[3::2], A[4::2]):
    a = int(a, 16); v = int(v, 16); lo, hi = 0, 6 * 10 ** 6; o = m.r32(a)
    while hi - lo > 1:
        n = (lo + hi) // 2; r = base.go(m, A[2], A[1], elf, limit=n); x = m.r32(a); g = m.regs; pc = g.pc & 0xffffffff; lr = g.lr & 0xffffffff; sp = g.r[1] & 0xffffffff; ch = []
        for i in range(14):
            sp = m.r32(sp + 4) if m.mapped(sp, 8) else 0
            if not sp or not m.mapped(sp, 32): break
            ch.append(m.r32(sp + 20))
        m.reset()
        if x == v: hi = n; best = (n, pc, lr, ch)
        else: lo = n
    print('%x: %08x -> %08x at %d pc %x lr %x chain %s' % (a, o, v, best[0], best[1], best[2], ' '.join('%x' % c for c in best[3])), flush=True)
