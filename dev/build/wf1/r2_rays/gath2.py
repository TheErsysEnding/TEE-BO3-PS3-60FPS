"""gath2.py: cost tree of the one call of 670bf4 of the prediction, and how many instructions each body needs"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *; from cap import own, tree
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); m.option('cleanstack', 1); own(m); m._st = None
    m.hook(0x670bf4, stop=True); r = run(m, 'main'); m.unhook(0x670bf4); m.keep(); m.ext(); R = r.regs.copy(); R.lr = 0xfffffff0
    m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = m.go(R, 10 ** 8, False); p = m.profile(); m.option('mode', 0); m.reset()
    print(snap, 'cold %.3f ms %d instructions' % (x.cyc / 3192e3, x.n)); p.show(22, 'fn'); tree(m, p, 0x66e764, 0.003, 7)
    a0 = m.regs; T = {}
    # instructions per body: run from call to call
    L = []
    m.hook(0x66d990, stop=True); y = m.go(R, 10 ** 8, False); last = None; n0 = 0
    while y.stop in ('hook', 'addr'):
        c = y.regs.copy(); e = c.r[5] & 0xffffffff; L.append((m.r32(e + 592), m.read(e + 2, 1)[0], y.n)); m.unhook(0x66d990); lr = c.lr & 0xffffffff; m.hook(lr, stop=True); z = m.go(c, 10 ** 8, False); L[-1] += (z.n,); m.unhook(lr); m.hook(0x66d990, stop=True); y = m.go(z.regs.copy(), 10 ** 8, False)
    m.unhook(0x66d990); print('   entity/type: instructions in front, inside:', ['%d/%d: %d %d' % t for t in L if len(t) == 4]); m.close()
