"""ents.py snap : the objects that the main thread computes itself in the figure step (e506c, e5404 -> e3484): number, type, flags, instructions and model cycles of each"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
snap = sys.argv[1]; m = mach(snap, 'main'); m.option('mode', 2); L = []; st = [0]
def before(a):
    def h(m):
        ea = m.regs.r[31] & 0xffffffff
        e = m.regs.r[4] & 0xffffffff; k = m.regs.copy(); t = m._parse; r = m.call(0xe3484, *[m.regs.r[i] for i in range(3, 9)], check=False); m.regs = k; L.append((a, e, r.n, getattr(r, 'cyc', 0), m.read(ea, 1592) if ea > 0x100000 else bytes(1592), ea)); m.regs.pc = a + 4; return None
    return h
for a in (0xe506c, 0xe5404): m.hook(a, py=before(a), args=0, log=False)
r = go(m, 'main', snap); print(r.stop, r.n)
import struct
for a, e, n, c, b, ea in L:
    w = lambda o: struct.unpack_from('>I', b, o)[0]
    print('%x ent %4d at %x type %2d flags604 %08x 1584 %08x 1588 %08x  1000:%x 1004:%x 992:%x 1032:%x 870:%x n %6d cyc %8d = %.1f us' % (a, e, ea, b[951], w(604), w(1584), w(1588), w(1000), w(1004), w(992), w(1032), w(868) & 0xffff, n, c, c / 3200))
print(len(L), sum(x[2] for x in L), sum(x[3] for x in L) / 3.2e6)
