import struct, numpy as np
def vec(C, i): return np.array([struct.unpack('>f', struct.pack('>I', C.get(4 * i + c, 0)))[0] for c in range(4)])
def clip(P):
    for ax, lim, s in ((0, 0, 1), (0, 960, -1), (1, 0, 1), (1, 720, -1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]; da, db = s * (a[ax] - lim), s * (b[ax] - lim)
            if (da >= 0) != (db >= 0): t = da / (da - db); Q.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            if db >= 0: Q.append(b)
        P = Q
        if not P: return 0.0
    x = np.array([p[0] for p in P]); y = np.array([p[1] for p in P]); return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
