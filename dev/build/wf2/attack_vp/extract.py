"""Collects all vertex program blocks of the map in ONE file for the native test programs (offline).
progs.bin (little endian words): count, then per program: address, words, words of the block as the game brings it (memory copies build/heap)
also: checks how often blocks are the same, what the 16 byte head in front of every block says, and the list of the game's records that point to them"""
import sys, struct, mmap, json, collections, glob, os
sys.stdout.reconfigure(encoding='utf8', errors='replace')
R = '@BO3@/'; OUT = R + 'build/wf2/attack_vp/'
KEY = bytes.fromhex('00081e9c0000000000000000')
def heap():
    F = sorted(glob.glob(R + 'build/heap/*.bin')); L = []
    for p in F:
        a = int(os.path.basename(p)[:-4], 16); d = open(p, 'rb').read()
        if L and L[-1][0] + len(L[-1][1]) == a: L[-1][1] += d
        else: L.append([a, bytearray(d)])
    return L
def snap(name):
    d = R + 'logs/snap/%s/' % name; J = json.load(open(d + 'snap.json')); L = []; F = {}
    for a, n, f, o in J['regions']:
        if f not in F: h = open(d + f, 'rb'); F[f] = mmap.mmap(h.fileno(), 0, access=mmap.ACCESS_READ)
        L.append((int(a, 16), n, F[f], o))
    return L
def frame(name):
    h = open(R + 'logs/snap/%s/frame.cmd' % name, 'rb'); m = mmap.mmap(h.fileno(), 0, access=mmap.ACCESS_READ); o = 64; L = []
    while o + 8 <= len(m):
        a, n = struct.unpack_from('>2I', m, o); L.append((a, min(n, len(m) - o - 8), m, o + 8)); o += 8 + n
    return L
def scan(L, lo=0x30000000, hi=0x3a000000):
    """all blocks { address: (head 16 bytes, words) } that have the head the game's loader checks (0x0f ...)"""
    P = {}
    for a0, n, m, o in L:
        if not lo <= a0 < hi: continue
        k = m.find(KEY, o, o + n)
        while k >= 0:
            a = a0 + k - o
            if a % 4 == 0 and k - 16 >= o:
                hd = bytes(m[k - 16:k]); nw = struct.unpack_from('>H', hd, 10)[0]
                if hd[0] == 15 and struct.unpack_from('>H', hd, 8)[0] == 16 and k + 4 * nw <= o + n: P[a] = (hd, struct.unpack_from('>%dI' % nw, m, k))
                else: P.setdefault('odd', []).append((a, hd.hex(' ', 4)))
            k = m.find(KEY, k + 4, o + n)
    return P
def heapscan():
    return scan([(a, len(d), d, 0) for a, d in heap()])
if __name__ == '__main__':
    H = heapscan(); odd = H.pop('odd', []); print(len(H), 'blocks with head in the memory copies build/heap, without the usual head:', len(odd), odd[:5])
    S = {n: scan(snap(n)) for n in ('fire', 'r20')}; S.update({n: scan(frame(n)) for n in ('frame1', 'frame2', 'frame3')})
    for n, P in S.items():
        od = P.pop('odd', []); print('%-7s %d blocks, odd %d %s; same addresses as in heap: %d; missing %s; more %s' % (n, len(P), len(od), od[:3], len(set(P) & set(H)), ['%x' % a for a in set(H) - set(P)][:5], ['%x' % a for a in set(P) - set(H)][:5]))
    # heads
    C = collections.Counter(h[:2] + h[4:10] + h[12:] for h, w in H.values()); print('heads without the length:', [(k.hex(' ', 2), n) for k, n in C.most_common(12)])
    assert all(struct.unpack_from('>H', h, 2)[0] == struct.unpack_from('>H', h, 10)[0] + 4 + h[6] for h, w in H.values()), 'lengths in the head'
    with open(OUT + 'progs.bin', 'wb') as f:
        f.write(struct.pack('<I', len(H)))
        for a, (h, w) in sorted(H.items()): f.write(struct.pack('<2I', a, len(w)) + struct.pack('<%dI' % len(w), *w))
    print('different blocks', len({w for h, w in H.values()}))
    json.dump({n: sorted('%x' % a for a in P) for n, P in S.items()}, open(OUT + 'where.json', 'w'))
    # the same block words after version 19 in the snapshots: kept for the native test
    for n, P in S.items():
        with open(OUT + 'v19_%s.bin' % n, 'wb') as f:
            f.write(struct.pack('<I', len(P)))
            for a, (h, w) in sorted(P.items()): f.write(struct.pack('<2I', a, len(w)) + struct.pack('<%dI' % len(w), *w))
