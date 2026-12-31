import struct, numpy as np, sys
i = int(sys.argv[1]); S = 40 + 24 + 32 + 320; d = open('trimtest.out', 'rb'); d.seek(i * S); q = d.read(S)
print(struct.unpack_from('<10I', q)); C = np.array(struct.unpack_from('<3f', q, 40), float); G = np.array(struct.unpack_from('<3f', q, 52), float)
A = q[96:256]; P = np.array([struct.unpack_from('>3f', A, 40 * j) for j in range(4)], float); U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; print('camera', C, 'forward', G, np.linalg.norm(G)); print('P', P); print('U', U, np.linalg.norm(U), 'V', V, np.linalg.norm(V), 'depth', (c - C) @ G, 'D', c - C)
