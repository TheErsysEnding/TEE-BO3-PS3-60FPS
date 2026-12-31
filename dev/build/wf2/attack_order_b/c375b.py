"""c375b.py: which order of operations gives the last row 375 that the console wrote (from the camera record's world matrix and eye)?"""
import sys, itertools; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spu import *; sys.path.insert(0, '@BO3@/build/wf2/order'); import snap
D = []
for name in ('r20', 'fire'):
    m = snap.S(name); cur = m.u(0xe0be58)
    for fd in (cur, {0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}[cur]):
        pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); A = m.arr(pool, used // 4).astype(np.uint32); r = F32(m.arr(fd + 0x85080, 16)).reshape(4, 4); e = F32(m.arr(fd + 0x85100, 4)); vm = F32(m.arr(fd + 0x85000, 16)).reshape(4, 4); pm = F32(m.arr(fd + 0x85040, 16)).reshape(4, 4)
        k = np.nonzero(((A[:-1] & 0x3ffff) == 0x1efc) & (A[1:] == 372))[0]; S = {}
        for i in k:
            if A[i] >> 18 >= 17:
                f = F32(A[i + 2:i + 18]).reshape(4, 4)
                if np.abs(f[:3, [0, 1, 3]] - r[:3, [0, 1, 3]]).max() < 1e-4: S[f[3, 2]] = S.get(f[3, 2], []) + [f]
        D.append((name, r, e, vm, pm, S)); print(name, hex(fd), {q: (len(v), len({x.tobytes() for x in v})) for q, v in S.items()})
def forms():
    for p in itertools.permutations((0, 1, 2)):
        yield 'mul%d ma%d ma%d +t' % p, lambda r, e, p=p: fa(fma(e[p[2]], r[p[2]], fma(e[p[1]], r[p[1]], fm(e[p[0]], r[p[0]]))), r[3])
        yield 't+ ma%d ma%d ma%d' % p, lambda r, e, p=p: fma(e[p[2]], r[p[2]], fma(e[p[1]], r[p[1]], fma(e[p[0]], r[p[0]], r[3])))
        for q in range(3): pass
        yield 'mul%d ma%d t ma%d' % p, lambda r, e, p=p: fma(e[p[2]], r[p[2]], fma(e[3], r[3], fma(e[p[1]], r[p[1]], fm(e[p[0]], r[p[0]]))))
        yield 'mul%d t ma%d ma%d' % p, lambda r, e, p=p: fma(e[p[2]], r[p[2]], fma(e[p[1]], r[p[1]], fma(e[3], r[3], fm(e[p[0]], r[p[0]]))))
        yield '(mul%d ma%d)+(mul%d ma t)' % p, lambda r, e, p=p: fa(fma(e[p[1]], r[p[1]], fm(e[p[0]], r[p[0]])), fma(e[p[2]], r[p[2]], r[3]))
for n, f in forms():
    ok = [bool((np.float64(f(r, e)) == S[4.0][0][3]).all()) for name, r, e, vm, pm, S in D if 4.0 in S]; near = [int((np.float64(f(r, e)) == S[4.0][0][3]).sum()) for name, r, e, vm, pm, S in D if 4.0 in S]
    if sum(near) >= 13: print(n, ok, near)
for name, r, e, vm, pm, S in D: print(name, 'written', S[4.0][0][3].tolist(), 'weapon', [x[3].tolist() for x in S.get(np.float64(np.float32(.1)), [])][:2])
