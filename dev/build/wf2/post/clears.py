"""clears.py [rec]: all clears of a picture: step, target, format, window, mask; and the first draws that write into the target behind it"""
import sys; A = sys.argv[1:] or ['frame2']; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/post')
from pm import *
m = M(A[0], None); s = best(m); base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; R = {}; nd = 0
def flat():
    for a, me, V in walk(m, s):
        if isinstance(me, str): return
        if me >= 0x20000: continue
        ni = me >> 16; me &= 0xffff
        for i, v in enumerate(V): yield a, me if ni else me + 4 * i, v
for a, me, v in flat():
    if me == 0x1800:
        k = (v >> 4 & 0xfffff) - base - slot * 2 * ng
        if 0 <= k < 2 * ng:
            if k & 1: st.pop() if st else 0
            else: st.append(k >> 1)
    R[me] = v
    if me == 0x1808 and v == 0: nd += 1
    if me == 0x1d94:
        g = R.get; w = g(0x8c0, 0); h = g(0x8c4, 0); print('%08x step %s after draw %4d  mask %02x  fmt %x  colour %x pitch %x  depth %x pitch %x  scissor %d+%d x %d+%d  viewport %x %x  colour value %x depth value %x colour mask %x' % (a, NAMES[st[-1]] if st else '-', nd, v, g(0x208, 0), g(0x210, 0), g(0x20c, 0), g(0x214, 0), g(0x22c, 0), w & 0xffff, w >> 16, h & 0xffff, h >> 16, g(0x200, 0), g(0x204, 0), g(0x1d90, 0), g(0x1d8c, 0), g(0x324, 0)))
print(nd, 'draws')
