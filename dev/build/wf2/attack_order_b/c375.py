"""c375.py snap: the matrices 372..375 and 376..379 that the real console wrote into the command memory of both pictures, against the camera records of these pictures"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf2/order'); import snap, numpy as np
F = lambda u: np.frombuffer(np.asarray(u, dtype='>u4').tobytes(), '>f4').astype(np.float64)
for name in sys.argv[1:]:
    m = snap.S(name); cur = m.u(0xe0be58); org = [m.f(0x2552200 + 0x11c + 4 * i) for i in range(3)]
    for fd in (cur, {0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}[cur]):
        pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); A = m.arr(pool, 0x3c0000 // 4).astype(np.uint32); pic = m.u(fd + 0xca60c); print('=====', name, 'fd %x picture %d pool %x used %x' % (fd, pic, pool, used), 'bone origin now', org)
        k = np.nonzero(((A[:-1] & 0x3ffff) == 0x1efc) & (A[1:] == 372))[0]; C = collections.Counter(A[i + 2:i + 18].tobytes() for i in k if A[i] >> 18 >= 17)
        cams = [(j, m.arr(fd + 0x85000 + 336 * j + 0x80, 16).astype(np.uint32), m.arr(fd + 0x85000 + 336 * j + 0x100, 4).astype(np.uint32)) for j in range(8)]; cams = [c for c in cams if F(c[1]).any()]
        for j, r, e in cams: print('  camera', j, 'rows', [['%.9g' % x for x in q] for q in F(r).reshape(4, 4)], 'eye', ['%.9g' % x for x in F(e)], 'near', m.f(fd + 0x85000 + 336 * j + 0x134), m.f(fd + 0x85000 + 336 * j + 0x138))
        for b, n in C.most_common(14):
            v = np.frombuffer(b, np.uint32); f = F(v).reshape(4, 4); s = ''
            for j, r, e in cams:
                R = F(r).reshape(4, 4); same = [''.join('=' if v.reshape(4, 4)[q, c] == r.reshape(4, 4)[q, c] else '.' for c in range(4)) for q in range(3)]
                if np.abs(f[:3, [0, 1, 3]] - R[:3, [0, 1, 3]]).max() < 1e-4: s += '  = camera %d (rows 0..2 bit for bit %s)' % (j, same); ex = R[3] + F(e)[0] * R[0] + F(e)[1] * R[1] + F(e)[2] * R[2]; s += ' exact last row %s' % ['%.6g' % x for x in ex]
            print('  x%-4d last row %s%s' % (n, ['%.7g' % x for x in f[3]], s))
        k = np.nonzero(((A[:-1] & 0x3ffff) == 0x1efc) & (A[1:] == 376))[0]; C = collections.Counter(A[i + 2:i + 18].tobytes() for i in k if A[i] >> 18 >= 17 and (F(A[i + 2:i + 14]).reshape(3, 4)[:, :3] == np.eye(3)).all())
        for b, n in C.most_common(6): print('  identity matrix 376.. x%d, last row' % n, ['%.9g' % x for x in F(np.frombuffer(b, np.uint32)).reshape(4, 4)[3]], 'origin - eye', [['%.9g' % float(np.float32(org[i] - F(e)[i])) for i in range(3)] for j, r, e in cams[:1]])
