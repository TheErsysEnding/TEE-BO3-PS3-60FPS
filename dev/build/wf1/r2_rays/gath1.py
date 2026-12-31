"""gath1.py: the bodies that 66e764 collects for the movement of the player (main): entity, type, distance of its box from the asked box, memory that the call changes, what 667588 returns / adds"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *; from cap import at
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); m.option('cleanstack', 1); R = at(m, 'main', 0x66e764, 1) if 0 else None
    m.hook(0x670bf4, stop=True); r = run(m, 'main'); assert r.stop in ('hook', 'addr'), r.stop; m.unhook(0x670bf4); m.keep(); m.ext(); R = r.regs.copy(); R.lr = 0xfffffff0
    L = []; st = []
    def h(mm):
        x = mm.regs.r; e = x[5] & 0xffffffff; q = x[4] & 0xffffffff; st.append(q); b = mm.rf(q + 16, 7); L.append([(e), mm.r32(e + 592), mm.read(e + 2, 1)[0], mm.read(e + 951, 1)[0], [round(v, 1) for v in mm.rf(e + 64, 6)], [round(v, 1) for v in b], []]); return 'original'
    def g(mm): x = mm.regs.r; L and L[-1][6].append('667588 r3 %x r7 %x' % (x[3] & 0xffffffff, x[7] & 0xffffffff)); return 'original'
    m.hook(0x66d990, py=h, args=0); m.hook(0x667588, py=g, args=0); out = []
    m.hook(0x66e8f4, py=lambda mm: out.append(mm.n if hasattr(mm, 'n') else 0) or 'original', args=0)
    x = m.go(R, 10 ** 8, False); print(snap, x.stop, x.n, 'instructions, box', L[0][5] if L else None)
    ch = [(a, o, b) for a, o, b in m.changed()]; print('   changed', sum(len(b) for a, o, b in ch), 'bytes:', ['%x+%x' % (a, len(b)) for a, o, b in ch][:40])
    for e, n, t2, t951, bx, q, c in L: d = [max(q[i] - bx[i + 3], bx[i] - q[i + 4] if len(q) > 6 else 0, 0) for i in range(3)]; print('   %x entity %d type %d/%d box %s distance %s' % (e, n, t2, t951, bx, [round(v) for v in d]), c)
    m.close()
