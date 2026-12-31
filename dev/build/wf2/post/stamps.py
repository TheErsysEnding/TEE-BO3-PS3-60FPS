"""time stamps of the chip in frame1: looks for the table of reports (16 bytes each: time in ns, value, 0) with four sets of 96"""
from pm import *
m = M('frame1', None); base, slot = m.h[14], m.h[15]; b, n, d, o = m.R[0]
a = np.frombuffer(d, '>u4', n // 4, o)
# report numbers base..base+383; search a start address A (128-aligned) with plausible times at 16*(base+2*k)
t = a.reshape(-1, 4); hi, lo, v, z = t[:, 0], t[:, 1], t[:, 2], t[:, 3]
import collections
ok = (hi > 0) & (hi < 0x10000) & (z == 0); idx = np.nonzero(ok[:-1] & ok[1:] & (hi[:-1] == hi[1:]) & (np.abs(lo[1:].astype(np.int64) - lo[:-1].astype(np.int64)) < 40000000))[0]
r = np.split(idx, np.nonzero(np.diff(idx) > 2)[0] + 1)
r = sorted(r, key=len)[::-1][:6]
for q in r: print(len(q), '%x' % (0x30000000 + 16 * int(q[0])), '%x' % (0x30000000 + 16 * int(q[-1])))
