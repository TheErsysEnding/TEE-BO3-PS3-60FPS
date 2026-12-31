"""callers.py f [f ...] : all direct bl/b to f in the finished program zm_t35s"""
import sys, bisect; sys.path.insert(0,'@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from elfppc import Elf
import numpy as np
E = Elf('@BO3@/build/patch/zm_t35s.elf')
w = np.array(E.W, dtype=np.uint32); a = E.B + 4 * np.arange(len(w), dtype=np.int64); br = (w >> 26) == 18; d = (w & 0x3fffffc).astype(np.int64); d = np.where(d & 0x2000000, d - 0x4000000, d); t = np.where((w & 2) != 0, d, a + d)
def fs(x): i = bisect.bisect_right(E.starts, x) - 1; return E.starts[i]
def callers(f):
    i = np.nonzero(br & (t == f))[0]; return [(int(a[k]), int(w[k] & 1)) for k in i]
if __name__ == '__main__':
    for x in sys.argv[1:]:
        f = int(x, 16); L = callers(f); print('%x: %d ' % (f, len(L)), ' '.join('%s%x(%x)' % ('' if l else 'b:', c, fs(c)) for c, l in L[:70]))
