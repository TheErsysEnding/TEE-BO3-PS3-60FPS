"""who touches a data address: x.py addr[+len] ...   a = address built, l = load, s = store; function in brackets"""
import sys, numpy as np, bisect, pickle
O = '@BO3@/build/wf1/r2_waitdraw/t/'
V = np.load(O + 'x_v.npy', mmap_mode='r'); A = np.load(O + 'x_a.npy', mmap_mode='r'); starts = pickle.load(open(O + 'meta_new.pkl', 'rb'))[2]
def own(a): return starts[bisect.bisect_right(starts, a) - 1]
def show(a, n=1, lim=60):
    i, j = np.searchsorted(V, a), np.searchsorted(V, a + n)
    last = None; o = ''
    c = 0
    for q in range(i, j):
        v = int(V[q]); x = int(A[q])
        if v != last:
            if o: print(o)
            o = '%x:' % v; last = v; c = 0
        c += 1
        if c <= lim: o += ' %s%x(%x)' % ('als'[x & 3], x & ~3, own(x & ~3))
        elif c == lim + 1: o += ' ...'
    if o: print(o)
if __name__ == '__main__':
    for q in sys.argv[1:]:
        a, n = (q.split('+') + ['1'])[:2]; print('--', q); show(int(a, 16), int(n, 16))
