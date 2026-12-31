"""noop.py snap: which jobs of a picture change nothing in the memory (apart from queue, stack and job records)"""
import sys; sn = sys.argv[1]; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
S = Sim(sn, T35, order='lazy', skip=['r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_shaderpatch_ps3']); m = S.m; run0 = S.run; R = collections.OrderedDict(); depth = [0]
w = m.r32(0x198714c); print(sn, 'world %x: static cells.. words 38c %x 390 %x, 394.. %s; dynents %d / %d' % (w, m.r32(w + 0x38c), m.r32(w + 0x390), ['%x' % x for x in m.r32(w + 0x394, 6)], m.r32(0x1c23228), m.r32(0x1c2322c)))
def skip(a): return 0xe46400 <= a < 0xe46a00 or 0x38f38000 <= a < 0x38f80000 or 0x41000000 <= a < 0x41140000 or 0xd0001000 <= a < 0xd0100000 or 0x10000000 <= a < 0x10100000 or 0xe00000 <= a < 0xe20000 and False
def run(j):
    if depth[0]: return run0(j)
    depth[0] += 1; m.keep(); ok = run0(j); C = [(a, b) for a, b in ((x[0], x[1]) for x in m.changed()) if not skip(a)]; depth[0] -= 1
    q = R.setdefault(S.name(j), [0, 0, []]); q[0] += 1; n = sum(len(b) if isinstance(b, (bytes, bytearray)) else b for a, b in C)
    if not C: q[1] += 1
    q[2].append(n); return ok
S.run = run
def end(m): raise SystemExit
m.hook(0x1e3ea4, py=end)
try: S.picture()
except SystemExit: pass
for k, (n, z, L) in R.items(): print('%-28s %4d jobs, %4d without any effect; bytes changed: %s' % (k, n, z, ' '.join(map(str, L))[:200]))
