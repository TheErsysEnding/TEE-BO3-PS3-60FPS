"""rec1.py frame: the records (0xca) of the job r_shaderpatch for effect templates in a recording, with everything around them"""
import sys, struct, numpy as np, pickle
fr = sys.argv[1] if len(sys.argv) > 1 else 'frame3'
F = np.memmap('@BO3@/logs/snap/%s/frame.cmd' % fr, np.uint8, 'r'); print(fr, len(F), bytes(F[:72])[:72].hex(' ', 4))
at = lambda a, n: bytes(F[72 + a - 0x30000000:72 + a - 0x30000000 + n])
w = np.frombuffer(at(0x380f0000, 0x5a0000), '>u4').reshape(-1, 4)
k = np.nonzero((w[:, 0] >> 24) == 0xca)[0]; print(len(k), 'records', np.unique(w[k, 0] >> 16 & 255, return_counts=True))
import collections
C = collections.Counter(int(x) for x in w[k, 2]); print(len(C), 'templates')
for i in list(k[:3]) + list(k[-3:]): print('%x' % (0x380f0000 + 16 * i), ' '.join('%08x' % x for x in w[i:i + 6].ravel()))
