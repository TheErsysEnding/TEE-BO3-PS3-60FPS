"""karte2t.py: offline test of karte2.py with the recording frame2: copy 1 = the six small things near lamp 4 moved by one last bit and the depth changed by one step on them; copy 2 = copy 0; copy 3 = like copy 1 and ONE more value changed where nothing moved (must be found)"""
import os, struct, sys, numpy as np
def main():
    import karte2 as K; global D; T = '@BO3@/build/wf2/shadow/cut/run/karte/'; os.makedirs(T, exist_ok=True); R = np.memmap('@BO3@/logs/snap/frame2/frame.cmd', np.uint8, 'r'); reg = {}; o = 64
    while o + 8 <= len(R): a, n = struct.unpack('>2I', bytes(R[o:o + 8])); reg[a] = (o + 8, n); o += 8 + n
    def rd(a, n):
        for b, (q, l) in reg.items():
            if b <= a and a + n <= b + l: return bytes(R[q + a - b:q + a - b + n])
    P = {a: bytearray(rd(a, n)) for a, n in K.PARTS}; head = bytes(R[:64])
    def save(i, P):
        with open(T + 'copy%d.bin' % i, 'wb') as f:
            f.write(head)
            for a, n in K.PARTS: f.write(struct.pack('>2I', a, n)); f.write(P[a])
            f.write(struct.pack('>2I', 0x2c9b580, 128)); f.write(bytes(128))
    save(0, P); c0 = K.Copy(T + 'copy0.bin'); W = K.draws(c0); import collections; print('draws per map:', collections.Counter(K.NAME[d[0]] for d in W), 'viewports', {d[0]: tuple(K.F(np.array(d[6], np.uint32))) for d in W})
    M = [d for d in W if d[0] in (3, 5) and d[3] == 498]; print('things moved by hand:', len(M)); need = [(d[2], d[3], d[1]) for d in M]
    for i0, n, p in need:
        a = 0x30000000 + i0; x = rd(a & ~15, (a & 15) + 2 * n + 15 & ~15); ix = np.frombuffer(x[a & 15:(a & 15) + 2 * n], '>u2'); lo, hi = int(ix.min()), int(ix.max()); K.MESH[a & ~15] = x; b = 0x30000000 + (p & 0x7fffffff) + 8 * lo; K.MESH[b & ~15] = rd(b & ~15, (b & 15) + 8 * (hi - lo + 1) + 15 & ~15)
    get = lambda a, n: next((v[a - b:a - b + n] for b, v in K.MESH.items() if b <= a and a + n <= b + len(v)), None)
    Q = {a: bytearray(b) for a, b in P.items()}; hit = 0
    for d in M:
        row = np.frombuffer(d[4], np.uint32)[12:16].astype('>u4').tobytes(); new = bytearray(row); new[4:8] = struct.pack('>I', struct.unpack('>I', row[4:8])[0] + 64)                # y a little further
        for a in (0x30000000, 0x380d0000):
            k = Q[a].find(row)
            while k >= 0: Q[a][k:k + 16] = new; hit += 1; k = Q[a].find(row, k + 1)
    z = np.frombuffer(bytes(Q[K.MAPS]), '>u4').astype(np.uint32).copy(); tot = 0
    for mp, o, size in ((3, 3 * 0x40000, 512), (5, 0x200000, 1024)):
        g, miss = K.cover([d for d in M if d[0] == mp], get, size); q = z[o:o + size * size].reshape(size, size); inner = g.copy(); inner[1:] &= g[:-1]; inner[:-1] &= g[1:]; inner[:, 1:] &= g[:, :-1]; inner[:, :-1] &= g[:, 1:]; q[inner] += 256; tot += int(inner.sum()); print('  ', K.NAME[mp], 'values changed on the things:', int(inner.sum()))
    Q[K.MAPS] = bytearray(z.astype('>u4').tobytes())
    print('placements changed in the commands: %d, values changed in the map: %d' % (hit, tot)); save(1, Q); save(2, P); y, x = np.argwhere(~g)[1000]; q[y, x] += 256; Q[K.MAPS] = bytearray(z.astype('>u4').tobytes()); save(3, Q)
    bad = K.evaluate([K.Copy(T + 'copy%d.bin' % i) for i in range(4)], [0, 1, 0, 1]); print('TEST', 'passed: only the value that was changed without a reason is reported (pairs 0-3 and 2-3)' if bad == 2 else 'FAILED (%d)' % bad); return 0 if bad == 2 else 1
