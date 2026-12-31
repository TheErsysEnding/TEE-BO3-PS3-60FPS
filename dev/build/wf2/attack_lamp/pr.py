"""pr.py addr words ...: memory of both snapshots side by side"""
import sys, struct, mmap
def op(s): f = open('@BO3@/logs/snap/%s/mem.bin' % s, 'rb'); return mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
M = {s: op(s) for s in ('r20', 'fire')}
def r32(s, a, n=1): o = a - 0x10000 + 72 if a < 0x10000000 else a - 0x30000000 + 52232288; return struct.unpack_from('>%dI' % n, M[s], o)
if __name__ == '__main__':
    A = sys.argv[1:]
    for a, n in zip(A[::2], A[1::2]):
        a, n = int(a, 16), int(n); x, y = r32('r20', a, n), r32('fire', a, n)
        for i in range(0, n, 8): print('%08x +%-3x r20  ' % (a + 4 * i, 4 * i) + ' '.join('%08x' % q for q in x[i:i + 8])); 
        for i in range(0, n, 8):
            if x[i:i + 8] != y[i:i + 8]: print('%08x +%-3x fire ' % (a + 4 * i, 4 * i) + ' '.join('%08x' % q if q != p else '   .    ' for p, q in zip(x[i:i + 8], y[i:i + 8])))
