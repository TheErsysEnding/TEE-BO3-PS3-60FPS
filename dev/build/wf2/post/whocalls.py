"""who calls a function (bl/b) or holds its address (tables): callers.py addr ..."""
import sys; A = [int(x, 16) for x in sys.argv[1:]]; sys.argv = ['x']
import numpy as np
from findw import w, b, n
def callers(t):
    op = w >> 26; ix = np.nonzero(op == 18)[0]; li = (w[ix] & 0x3fffffc).astype(np.int64); li = np.where(li & 0x2000000, li - 0x4000000, li); tgt = np.where(w[ix] & 2, li, b + 4 * ix.astype(np.int64) + li); return [(b + 4 * int(i), int(w[i] & 1)) for i in ix[tgt == t]]
def holders(t): return [b + 4 * int(i) for i in np.nonzero(w == t)[0]]
if __name__ == '__main__':
    for t in A: print('%x' % t, 'called at', ' '.join('%x%s' % (a, '' if l else '(b)') for a, l in callers(t)[:60]), '| value at', ' '.join('%x' % h for h in holders(t)[:20]))
