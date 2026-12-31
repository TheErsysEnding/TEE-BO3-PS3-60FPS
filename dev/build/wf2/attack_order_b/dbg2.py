import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref
w = World('r20'); a = ref.All(w); cull = open(ME + '/sim/cull_org.bin', 'rb').read(); s = msim.Script(); w.base(s, cull)
q = msim.Script(); w.one(s, w.rec)
# the same run once more, now with the corner table and the bones of the last surface
old = w.one
def one2(sc):
    q = msim.Script(); rec = w.rec; q.M(w.fd + 0x85000, np.asarray(rec, '>u4').tobytes()); q.M(w.pool + HEAD + 0x80, np.asarray(rec[32:48], '>u4').tobytes() + np.asarray(rec[64:68], '>u4').tobytes()); q.R(0, 0x3fffc); q.R(1, 0x3f400, 0x8000); q.R(3, 0x17700); q.R(4, 0); q.R(5, 0); q.X(0x1d020, None, 200); q.d(0x7180, 0x10000); q.d(0x2f780, 224 * 64); q.d(0x21560, 80); q.d(0x17700, 0x2900); sc.b += b'\0' + P32(ord('F'), len(q.b)) + q.b; sc.want += q.want
one2(s); O, txt, rc = msim.run('', w.regs, s, 't2', exe='/tmp/aob_cull_org'); print(rc, txt[-200:]); D = [o[2] for o in O if o[0] == 'd']
x = a.S[-1]; j = len(a.S) - 1; H = ref.chip(a, F32(a.M.reshape(-1)).reshape(-1, 3, 4), chipmat(w.rec), fs(w.org, F32(w.rec[64:67]))); h = H[a.n0[j]:a.n0[j + 1]]; V = F32(np.frombuffer(D[0], '>u4')[:4 * x.nv]).reshape(-1, 4); print('surface', x.nv, x.nt, x.cnt, 'nb', x.nb)
X_, Y_ = h[:, 0] / h[:, 3] * 480, -h[:, 1] / h[:, 3] * 360
for i in list(range(0, 6)) + list(range(x.nv - 4, x.nv)): print(i, 'SPE %.4f %.4f code %08x' % (V[i, 0], V[i, 1], np.frombuffer(D[0], '>u4')[4 * i + 2]), ' mine %.4f %.4f w %.3f' % (X_[i], Y_[i], h[i, 3]), x.B[i], x.W[i])
print('cam', F32(np.frombuffer(D[2], '>u4')).reshape(5, 4).tolist()); pm = F32(np.frombuffer(D[1], '>u4')).reshape(-1, 4, 4); print('PM[0]', pm[0].tolist()); print('M[0]', F32(x.M[0].reshape(-1)).reshape(3, 4).tolist())
