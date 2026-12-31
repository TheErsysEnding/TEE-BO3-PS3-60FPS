"""bufs.py: finds all 'buffers' records of the models in a recorded picture (record of the surface: word 12 = pointer to it; 20 words: 0 number of ?, 1 vertices, 2 bytes, 13 position stream, 14 second stream, 15 weights, 16 indices; bit 31 = main memory)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def main(m): r = [r for r in m.R if r[0] == 0x30000000][0]; return np.frombuffer(m.d, '>u4', r[1] // 4, r[2])
def surfaces(W, lo=0, hi=None):
    """records that look like a surface: list of (address, words, address of the buffers record)"""
    N = len(W); hi = hi or N; Q = []
    for c in range(lo, hi, 1 << 22):
        e = min(hi, c + (1 << 22)); A = W[c:min(N, e + 32)]; n = (e - c) // 4
        p = A[12::4].astype(np.uint32); n = min(n, len(p), (len(A) - 13) // 4); p = p[:n]; k = np.nonzero((p >= 0x30000000) & (p < 0x39f00000) & ((p & 15) == 0))[0]; k = k[4 * k + 28 <= len(A)]
        w6 = A[4 * k + 6].astype(np.uint32); k = k[((w6 >> 16) != 0) & ((w6 & 0xffff) != 0)]; b = (A[4 * k + 12].astype(np.int64) - 0x30000000) // 4; g = b + 20 < N; k = k[g]; b = b[g]
        cnt = W[b + 1].astype(np.int64); sz = W[b + 2].astype(np.int64); base = A[4 * k + 7].astype(np.int64)
        g = (W[b].astype(np.int64) <= 16) & (cnt != 0) & (cnt <= 65535) & (sz >= 8 * cnt) & (sz <= 16 * cnt + 4096) & (base + (A[4 * k + 6].astype(np.int64) >> 16) <= cnt)
        Q += [(0x30000000 + 4 * (c + 4 * int(x)), int(y)) for x, y in zip(k[g], b[g])]
    return Q
if __name__ == '__main__':
    rec = sys.argv[1]; m = Mem(rec); W = main(m); Q = surfaces(W); B = collections.defaultdict(list)
    for s, b in Q: B[b].append(s)
    print(rec, 'surfaces', len(Q), 'buffers', len(B))
    for b in sorted(B)[:12]: print('%x' % (0x30000000 + 4 * b), 'surfaces', len(B[b]), ' '.join('%x' % int(v) for v in W[b:b + 24]))
    tot = collections.Counter(); X = np.array([W[b:b + 24] for b in B], np.uint32)
    for i in range(13, 18): print('word', i, 'main', int((X[:, i] >> 31).sum()), 'chip', int(((X[:, i] >> 31) == 0).sum()), 'zero', int((X[:, i] == 0).sum()))
