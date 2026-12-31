"""whocalls.py addr..: every bl/b to an address in the executable (own scan of the text)"""
import sys, struct, mmap
import numpy as np
E = '@BO3@/build/patch/zm_all10.elf'; W = np.memmap(E, '>u4', 'r', offset=0, shape=(0xdc0000 // 4,))
def calls(t):
    a = np.arange(len(W), dtype=np.int64) * 4 + 0x10000; op = W >> 26 == 18; li = (W & 0x3fffffc).astype(np.int64); li = np.where(li & 0x2000000, li - 0x4000000, li); d = np.where(W & 2, li, a + li)
    return a[op & (d == t)], W[op & (d == t)]
if __name__ == '__main__':
    for t in sys.argv[1:]:
        t = int(t, 16); a, w = calls(t); print('%x: %s' % (t, ' '.join('%x%s' % (x, '' if y & 1 else '(b)') for x, y in zip(a, w))))
