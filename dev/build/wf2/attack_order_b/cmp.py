"""cmp.py name...: the culling programs sim/<name>.bin on both snapshots with their own camera: cycles (model of the emulator), triangles that stay, wrong ones against ref.py"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref
for name in ('r20', 'fire'):
    w = World(name); a = ref.All(w); base = None; c379 = fs(w.org, F32(w.rec[64:67])); V = {}
    for wp, near in ((False, 4.0), (True, .1)): H = ref.chip(a, F32(a.M.reshape(-1)).reshape(-1, 3, 4), chipmat(w.rec, wp), c379); V[wp] = (H, near)
    for v in ARG:
        s = msim.Script(); w.base(s, open(ME + '/sim/%s.bin' % v, 'rb').read()); w.one(s, w.rec); O, txt, rc = msim.run('', w.regs, s, 'cmp', exe='/tmp/aob_' + v); assert rc == 0, txt[-500:]; X, R, mem = w.lists(O); g = np.concatenate([removed(x.I, R[k]) if R[k] is not None else np.zeros(x.nt, bool) for k, x in zip(a.id, a.S)]); bad = [int(ref.judge(H, a.T[g], n)[0].sum()) for H, n in V.values()]
        q = X; print('%-5s %-4s cycles %8d instructions %8d | triangles %d, stay %d, full lists %d, memory %d | wrong for figure / weapon %s' % (name, v, q[2], q[3], len(g), int((~g).sum()), sum(R[k] is None for k in a.id), mem, bad), '| against the first: %d more, %d fewer' % (int((base & ~g).sum()), int((g & ~base).sum())) if base is not None else '')
        if base is None: base = g
