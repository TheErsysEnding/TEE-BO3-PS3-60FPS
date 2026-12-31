"""spos.py: the corner calculation of cull.c (bones + corners) in exact SPU arithmetic for numpy; own(...) with fix = True adds the last row c375 like my corrected program"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref
from mass import Lab, cams
T_ = np.array([0x7FFBE0, 0x7F87A6, 0x70EF72, 0x708B40, 0x638B12, 0x633AEA, 0x5792C4, 0x574AA0, 0x4CCA7E, 0x4C9262, 0x430A44, 0x42D62A, 0x3A2E12, 0x39FDFA, 0x3215E4, 0x31F1D2, 0x2AA9BE, 0x2A85AC, 0x23D59A, 0x23BD8E, 0x1D8576, 0x1D8576, 0x17AD5A, 0x17AD5A, 0x124543, 0x124543, 0x0D392D, 0x0D392D, 0x08851A, 0x08851A, 0x041D07, 0x041D07], np.uint64)
def recip(W):
    """spu_re: estimate and interpolation"""
    b = np.asarray(W, np.float64).view(np.uint64); s = b >> np.uint64(63); e = (b >> np.uint64(52)).astype(np.int64) & 2047; f = (b >> np.uint64(29)) & np.uint64(0x7fffff); z = (b << np.uint64(1)) == 0
    t = T_[(f >> np.uint64(18)).astype(np.int64)]; r = (np.uint64(1 << 32) | (t & np.uint64(0x7ffc00)) << np.uint64(9)) - (t & np.uint64(0x3ff)) * (f & np.uint64(0x7ffff)); ex = 1023 - (e - 1023) - 1; lo = (r >> np.uint64(32)) == 0; r = np.where(lo, r << np.uint64(1), r); ex = ex - lo; m = (r >> np.uint64(9)) & np.uint64(0x7fffff); o = (s << np.uint64(63) | ex.astype(np.uint64) << np.uint64(52) | m << np.uint64(29)).view(np.float64); return np.where(z, np.copysign(2.0 ** 128, W), o)
def klass(a):
    """number of weights the program uses for every corner (a group of 4 takes the way of its last corner)"""
    O = []
    for x in a.S:
        e = np.cumsum(x.cnt[:3]) >> 2; g = np.arange((x.nv + 3) >> 2); k = np.where(g < e[0], 1, np.where(g < max(e[0], e[1]), 2, np.where(g < max(e[0], e[1], e[2]), 3, 4))); O.append(np.repeat(k, 4)[:x.nv])
    return np.concatenate(O)
def own(a, M, rec, org, K, fix=False, row=None):
    F = F32(rec); C, eye = F[32:48].reshape(4, 4), F[64:67]; sc = np.array([480.0, -360.0, 1.0]); ax, bx, cx = [fm(C[i][[0, 1, 3]], sc) for i in range(3)]; d = fs(org, eye); m = M.copy(); m[:, :, 3] = fa(m[:, :, 3], d); o = []
    for j in range(4): o.append(fma(cx[None], m[:, 2, j, None], fma(bx[None], m[:, 1, j, None], fm(ax[None], m[:, 0, j, None]))))
    if fix or row is not None: r = rowmat(np.append(eye, 1.0), C) if row is None else row; o[3] = fa(o[3], fm(r[[0, 1, 3]], sc))
    p = fma(a.P, a.sc[:, None], a.og); T = lambda k: fma(p[:, 2, None], o[2][a.B[:, k]], fma(p[:, 1, None], o[1][a.B[:, k]], fma(p[:, 0, None], o[0][a.B[:, k]], o[3][a.B[:, k]]))); t0 = T(0); r = np.where((K == 1)[:, None], t0, fm(t0, a.W[:, 0, None]))
    for k in (1, 2, 3): r = np.where((K > k)[:, None], fma(T(k), a.W[:, k, None], r), r)
    W = r[:, 2]; rc = recip(W); rc = fma(fnms(W, rc, 1.0), rc, rc); return fm(r[:, 0], rc), fm(r[:, 1], rc), W / np.where(K == 1, 1.0, 255.0), r
def window(H): w = np.where(H[:, 3] == 0, 1.0, H[:, 3]); return H[:, 0] / w * 480, -H[:, 1] / w * 360, H[:, 3]
if __name__ == '__main__':
    # check of this copy against the corner table of the emulator (last surface)
    lab = Lab('r20'); w, a = lab.w, lab.a; K = klass(a); r = np.random.default_rng(5); C = cams(lab, 6, r, [0.0, 3000.0, 50000.0]); s = msim.Script(); w.base(s, open(ME + '/sim/org.bin', 'rb').read()); Ms = []
    for c in C:
        q = msim.Script(); rec = c['rec']; q.M(w.fd + 0x85000, np.asarray(rec, '>u4').tobytes()); q.M(w.pool + HEAD + 0x80, np.asarray(rec[32:48], '>u4').tobytes() + np.asarray(rec[64:68], '>u4').tobytes()); Ms.append(lab.move(c['sh'], q))
        for k in range(len(w.F)): q.M(w.pool + HEAD + 0x100 + 32 * k + 20, struct.pack('>3f', *c['org']))
        q.R(0, 0x3fffc); q.R(1, 0x3f400, 0x8000); q.R(3, 0x17700); q.R(4, 0); q.R(5, 0); q.X(0x1d020, None, 200); q.d(0x7180, 0x10000); s.b += b'\0' + P32(ord('F'), len(q.b)) + q.b; s.want += q.want
    O, txt, rc = msim.run('', w.regs, s, 'spos', exe='/tmp/aob_org'); assert rc == 0, txt; x = a.S[-1]; n0 = a.n0[-2]
    for c, M, o in zip(C, Ms, [o[2] for o in O if o[0] == 'd']):
        V = F32(np.frombuffer(o, '>u4')[:4 * x.nv]).reshape(-1, 4); X, Y, W, _ = own(a, M, c['rec'], c['org'], K); print('offset', c['off'], 'corner table equal to my copy bit for bit:', bool((V[:, 0] == X[n0:]).all() and (V[:, 1] == Y[n0:]).all()), 'corners', x.nv)
