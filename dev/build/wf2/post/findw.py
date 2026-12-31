"""searches the code for instructions with a given low half (ori/addi), e.g. method numbers; uses the snapshot r20c"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src')
import numpy as np
from hudfind import S
m = S('fire'); b, n, e, o = [r for r in m.R if r[0] <= 0x10000 < r[0] + r[1]][-1]; w = np.frombuffer(e, '>u4', n // 4, o)
if __name__ == '__main__':
    for s in A:
        v = int(s, 16); ix = np.nonzero(((w & 0xffff) == v) & (((w >> 26) == 24) | ((w >> 26) == 14) | ((w >> 26) == 25) | ((w >> 26) == 12) | ((w >> 26) == 32)))[0]
        print(s, len(ix), ' '.join('%x' % (b + 4 * i) for i in ix[:70]))
