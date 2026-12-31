"""t2.py [cull image exe]: the snapshot's own camera: my reference against the culling program: which side is the back, how many triangles could be left out, are wrong ones among the removed"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref, time
for name in ('r20', 'fire'):
    w = World(name); a = ref.All(w); cull = open(ME + '/sim/cull_org.bin', 'rb').read(); s = msim.Script(); w.base(s, cull); w.one(s, w.rec); O, txt, rc = msim.run('', w.regs, s, 't2', exe='/tmp/aob_cull_org'); assert rc == 0, txt; X, R, mem = w.lists(O)
    g = np.concatenate([removed(x.I, R[k]) if R[k] is not None else np.zeros(x.nt, bool) for k, x in zip(a.id, a.S)]); c379 = fs(w.org, F32(w.rec[64:67])); C = chipmat(w.rec); t = time.time()
    for mode in 'nz':
        H = ref.chip(a, F32(a.M.reshape(-1)).reshape(-1, 3, 4), C, c379, mode); F, P, cr = ref.judge(H, a.T, 4.0, exact=False); G, P, _ = ref.judge(H, a.T[g], 4.0); print(name, mode, 'triangles', len(a.T), 'removed', int(g.sum()), 'front and near the picture', int(F.sum()), '| removed and paintable:', int(G.sum()), 'with a sample', int(P.sum()), '| kept but not paintable', int((~g & ~F).sum()), '%.1f s' % (time.time() - t))
        q = cr[g]; q = q[np.isfinite(q)]; print('   cross product of the removed ones (front side is > 0): largest', np.sort(q)[-5:] if len(q) else '', 'removed with > 0 (outside of the picture)', int((q > 0).sum()))
