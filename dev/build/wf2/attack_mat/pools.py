import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/fpload']; from snapmem import Snap
s = Snap('r20c')
for t in range(80):
    a = 0x14f2780 + 24 * t; w = [s.u32(a + 4 * k) for k in range(6)]
    if w[0] and w[2] < 200000 and w[1] < 100000: print(t, ' '.join('%x' % x for x in w), 'end %x' % (w[0] + w[1] * w[2]))
