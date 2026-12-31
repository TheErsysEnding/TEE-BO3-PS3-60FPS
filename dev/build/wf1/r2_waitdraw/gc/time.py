"""time.py snaps: clock model: how long does the garbage collection of the effects take on the PPE when the SPEs leave it, with and without gc.S"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); A = sys.argv[:]; sys.argv = ['x', 'fire']; from dpnew import *; sys.argv = A
def nogc(S):
    for a in (0x2cda720, 0x2cf32d0, 0x2cc34d8, 0x2d0b9f0): assert S.m.r32(a) == 0x40f9a04f; S.m.w32(a, 0x35000000)
def pf(S): S.m.write(0xd4d800, open(D + 'gc/fxgc.bin', 'rb').read()); S.m.w32(0x281e08, 0x48000000 | (0xd4d800 - 0x281e08) & 0x3fffffc)
def watch(S):
    st = {}
    def a(m): q = m.r32(m.regs.r[3] & 0xffffffff, 0x9cc // 4)[0x9c8 // 4]; st['x'] = S.t, m.r32(q + 0x18), m.r32(q + 0x1c), m.r32(q + 0x850), m.regs.lr & 0xffffffff; return 'original'
    def b(m): t, lo, hi, need, lr = st['x']; q = m.r32(m.r32(0xe04b90) * 0 + QS[0]); print('     gc called from %x by %s: ring %d entries, need %x, %.1f us, %d left' % (lr, S.who, hi - lo, need, (S.t - t) / 3200, hi - m.r32(q + 0x18))); return 'original'
    QS = [0]
    def a2(m): QS[0] = (m.regs.r[3] & 0xffffffff) + 0x9c8; return a(m)
    S.m.hook(0x281d50, py=a2); S.m.hook(0x282084, py=b)
for sn in A[1].split(','):
    for n, f in (('SPE collects', []), ('PPE collects', [nogc]), ('PPE collects, fetches ahead', [nogc, pf])): S = one(sn, [portsize(15, 60), dp, watch] + f); line(sn + ' ' + n, S)
