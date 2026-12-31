"""chipfree.py: runs of zero bytes in the chip memory that are zero in ALL recordings (frame1, frame2, frame3), 64 KB and longer; also 'same in all' blocks of one repeated value"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
Z = None
for rec in ('frame1', 'frame2', 'frame3'):
    m = Mem(rec)
    for r in m.R: print(rec, '%x + %x' % (r[0], r[1])) if rec != 'frame1' or 1 else 0
    r = [r for r in m.R if r[0] == 0xc0000000][0]; f = np.memmap(path(rec), np.uint8, 'r'); n = r[1] >> 12; z = np.zeros(n, bool); o = r[3] if len(r) > 3 else r[2]
    for i in range(0, n, 256):
        b = np.asarray(f[o + (i << 12):o + (min(n, i + 256) << 12)]).reshape(-1, 4096); z[i:i + 256] = ~b.any(1)
    print(rec, 'zero pages', z.sum(), 'of', n, '= %.2f MB' % (z.sum() / 256)); Z = z if Z is None else Z & z
    np.save('@BO3@/build/wf2/mem/zero_%s.npy' % rec, z)
print('zero in all: %.2f MB' % (Z.sum() / 256))
i = 0
while i < len(Z):
    if Z[i]:
        j = i
        while j < len(Z) and Z[j]: j += 1
        if j - i >= 16: print('%x..%x  %d KB' % (0xc0000000 + (i << 12), 0xc0000000 + (j << 12), (j - i) * 4))
        i = j
    else: i += 1
