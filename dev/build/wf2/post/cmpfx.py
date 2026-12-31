"""compares the simulator's edge smoothing (made from the recorded 9c0000) with the recorded result f80000; how many pixels does the pass change at all?"""
from pm import *
m = M('frame1', None); g = lambda o: m.arr(0xc0000000 + o, 720 * 1024, '>u4').reshape(720, 1024)[:, :960].astype(np.uint32)
ch = lambda a: np.stack([a >> 16 & 255, a >> 8 & 255, a & 255, a >> 24], 2).astype(np.int32)
import glob
src, dst = ch(g(0x9c0000)), ch(g(0xf80000)); d = np.abs(src - dst)[:, :, :3].max(2); print('changed by the pass:', (d > 0).mean(), 'over 2:', (d > 2).mean(), 'max', d.max())
for f in sorted(glob.glob('sim/d2/*f80000*')):
    x = np.fromfile(f, '>u4').reshape(720, 960); e = np.abs(ch(x) - dst); print(f, 'different pixels', (e.max(2) > 0).mean(), 'over 1', (e.max(2) > 1).mean(), 'over 2', (e.max(2) > 2).mean(), 'max', e.max((0, 1)))
