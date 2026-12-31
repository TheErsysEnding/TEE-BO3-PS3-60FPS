"""phys1.py snap [least] [depth]: cost tree of the physics step 6753ac on the main thread and counts of its functions"""
import sys, collections; ARG = sys.argv[:]; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *; from cap import own, tree

A = ARG[1:] or ['fire']; snap = A[0]; least = float(A[1]) if len(A) > 1 else 0.01; depth = int(A[2]) if len(A) > 2 else 8
m = rig(snap, 'main'); m.option('cleanstack', 1); own(m); m._st = None
m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = run(m, 'main'); p = m.profile(); m.option('mode', 0)
print(snap, x.stop, x.n, '%.3f ms' % (x.cyc / 3192e3))
for f in (0x6753ac, 0x1bfa8, 0x1e70c, 0x1dbe0, 0x66ac88, 0x1d784, 0x966a88, 0x966828, 0x1f24c, 0x1f1a0, 0x6684b0, 0x1ad94, 0x209b8, 0x661ba8, 0x669068, 0x667588, 0x6775b4, 0x597470, 0x5971a0, 0x193aec, 0x966170, 0x676a24, 0x66be90, 0x6844d8, 0x5934ec):
    pass
tree(m, p, 0x6753ac, least, depth); m.close()
