"""stackroom.py: how much of the stack of every thread was never used (stack memory is zero at the start, the lowest byte that is not zero = deepest use since the start)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); pg = [p for p in range(0xd0000, 0xd1000) if m.mapped(p << 12, 4096)]; seg = []
    for p in pg:
        if seg and seg[-1][1] == p: seg[-1][1] = p + 1
        else: seg.append([p, p + 1])
    print(snap, 'mapped stack ranges:', ['%x..%x' % (a << 12, b << 12) for a, b in seg][:40])
    for a, b in seg:
        d = m.read(a << 12, (b - a) << 12); i = 0
        # split at long zero runs in front of used areas: list (start of zeros, end of zeros)
        import re
        z = [(x.start(), x.end()) for x in re.finditer(rb'\x00{3000,}', d)]
        print('   %x..%x' % (a << 12, b << 12), 'zero runs above 3000 bytes:', ['%x..%x (%d)' % ((a << 12) + s, (a << 12) + e, e - s) for s, e in z][:12])
    for who in ('main', 'server', 'helper'):
        try: m.thread(who); print('   ', who, 'sp now %x' % (m.regs.r[1] & 0xffffffff))
        except Exception as x: print('   ', who, type(x).__name__, x)
    m.close()
