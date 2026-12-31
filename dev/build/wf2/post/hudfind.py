"""finds the 2D part of a picture in the memory snapshots (running game): surface commands with the output buffers as target"""
from pm import *; import collections
class S(M):
    def __init__(s, snap):
        s.R = []; s.name = snap; s.h = [0] * 16; f = open(L + 'snap/%s/mem.bin' % snap, 'rb'); e = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        for r in json.load(open(L + 'snap/%s/snap.json' % snap))['regions']: s.R.append((int(r[0], 16), r[1], e, r[3]))
        s.nrec = len(s.R); s.base = 0x30000000
if __name__ == '__main__':
    for sn in ('r20', 'fire'):
        m = S(sn); b, n, d, o = [r for r in m.R if r[0] == 0x30000000][0]
        for tgt in (0x2900000, 0x23b0000):
            k = d.find(struct.pack('>I', tgt), o, o + n); H = []
            while k >= 0:
                a = b + k - o
                if k % 4 == 0 and m.u(a - 12) in (0x00180208, 0x00200208, 0x00140208, 0x000c0208, 0x00100208): H.append(a - 12)
                elif k % 4 == 0 and m.u(a - 4) in (0x00040210,): H.append(a - 4)
                k = d.find(struct.pack('>I', tgt), k + 1, o + n)
            print(sn, '%x' % tgt, ['%x' % h for h in H][:40])
