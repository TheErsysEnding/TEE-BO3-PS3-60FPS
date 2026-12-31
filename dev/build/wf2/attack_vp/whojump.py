import sys, struct, numpy as np
sys.argv = ['x', sys.argv[1], sys.argv[2], sys.argv[3]]; A, B = int(sys.argv[2], 16), int(sys.argv[3], 16)
E = open(sys.argv[1], 'rb').read(); ph = struct.unpack_from('>Q', E, 32)[0]; n = struct.unpack_from('>H', E, 56)[0]
for i in range(n):
    t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', E, ph + 56 * i)
    if t != 1 or not fs or not fl & 1: continue
    w = np.frombuffer(E, '>u4', fs // 4, off).astype(np.int64); k = np.arange(len(w)) * 4 + va
    for op, m, s in ((16, 0xfffc, 0x8000), (18, 0x3fffffc, 0x2000000)):
        q = np.nonzero((w >> 26) == op)[0]; d = w[q] & m; d = np.where(d & s, d - 2 * s, d); t2 = k[q] + d; r = (t2 >= A) & (t2 <= B)
        for a, b, x in zip(k[q][r], t2[r], w[q][r]):
            if not A <= a <= B or x & 1: print('%x -> %x  %08x %s' % (a, b, x, 'call' if x & 1 else 'jump'))
