import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref
w = World('r20'); a = ref.All(w); cull = open(ME + '/sim/cull_org.bin', 'rb').read(); s = msim.Script(); w.base(s, cull); w.one(s, w.rec); O, txt, rc = msim.run('', w.regs, s, 't2', exe='/tmp/aob_cull_org'); X, R, mem = w.lists(O)
c379 = fs(w.org, F32(w.rec[64:67])); C = chipmat(w.rec); H = ref.chip(a, F32(a.M.reshape(-1)).reshape(-1, 3, 4), C, c379); print('c379', c379, 'C', C.tolist())
for k, x in zip(a.id, a.S):
    j = a.id.index(k); h = H[a.n0[j]:a.n0[j + 1]]; W = h[:, 3]; X_, Y_ = h[:, 0] / np.where(W == 0, 1, W) * 480, -h[:, 1] / np.where(W == 0, 1, W) * 360; g = removed(x.I, R[k]) if R[k] is not None else np.zeros(x.nt, bool); t = x.I; cr = (X_[t[:, 1]] - X_[t[:, 0]]) * (Y_[t[:, 2]] - Y_[t[:, 0]]) - (Y_[t[:, 1]] - Y_[t[:, 0]]) * (X_[t[:, 2]] - X_[t[:, 0]])
    ins = (np.abs(X_) < 480).any() and (W > 4).all()
    if ins and len(R[k] if R[k] is not None else x.I): print(k, 'fig', x.fig, 'nt', x.nt, 'nb', x.nb, 'cnt', x.cnt, 'w %.1f..%.1f' % (W.min(), W.max()), 'x %.0f..%.0f y %.0f..%.0f' % (X_.min(), X_.max(), Y_.min(), Y_.max()), 'removed', int(g.sum()), 'removed with cross>0', int((g & (cr > 0)).sum()), 'kept with cross<-10', int((~g & (cr < -10)).sum()), 'list', R[k] is not None)
