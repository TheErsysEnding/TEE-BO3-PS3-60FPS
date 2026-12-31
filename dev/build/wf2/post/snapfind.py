"""snapfind.py hexword [snap]: where stands this 32 bit word in a snapshot (address, neighbours)"""
import json, struct, mmap, os, sys
def regions(snap='r20c'):
    D = '@BO3@/logs/snap/%s/' % snap; F = {}; L = []
    for r in json.load(open(D + 'snap.json'))['regions']:
        p = os.path.normpath(D + r[2])
        if p not in F: f = open(p, 'rb'); F[p] = (mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ), f)
        L.append((int(r[0], 16), r[1], F[p][0], r[3]))
    return L
def find(w, snap='r20c', step=4, mx=60):
    b = struct.pack('>I', w) if isinstance(w, int) else w
    for a, n, d, o in regions(snap):
        k = d.find(b, o, o + n); c = 0
        while k >= 0 and c < mx:
            if (k - o) % step == 0: yield a + k - o, d, k; c += 1
            k = d.find(b, k + 1, o + n)
if __name__ == '__main__':
    for a, d, k in find(int(sys.argv[1], 16), *(sys.argv[2:3] or ['r20c'])): print('%x:' % a, ' '.join('%x' % v for v in struct.unpack_from('>4I', d, k - 16)), '|', ' '.join('%x' % v for v in struct.unpack_from('>10I', d, k)))
