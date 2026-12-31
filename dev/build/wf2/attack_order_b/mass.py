"""mass.py snap cameras seed [exe image offsets...]: many cameras around the real figures. Every triangle that the culling program (exact SPU arithmetic) leaves out is judged by ref.py with the matrices that the
light job would write for the figures (near plane 4) and for the weapon (0.1). offset = distance of the scene from the middle of the world (the numbers of the game get rougher there)"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref, time, collections, json
class Lab:
    def __init__(s, name):
        s.w = w = World(name); s.a = ref.All(w); s.tx = []; s.L = []; s.M0 = F32(s.a.M.reshape(-1)).reshape(-1, 3, 4)
        for f in w.F:
            off = f[0][1]; ln = max(e[1] + 48 * e[3] for e in f) - off; n = (ln + 127) >> 7; adr = w.pool + ROOM + (off >> 7) * 144; q = w.m.arr(adr, 36 * n).astype(np.uint32).reshape(-1, 36); ix = np.unique(np.concatenate([(e[1] - off) // 4 + 12 * np.arange(e[3])[:, None] + np.array([3, 7, 11]) for e in f]).reshape(-1)); s.L.append((adr, q, ix))
        s.c0 = s.corners(s.M0)
    def corners(s, M):
        """corners relative to the origin of the bones"""
        a = s.a; R = sum((a.W[:, k] / 255.0)[:, None, None] * M[a.B[:, k]] for k in range(4)); p = a.P * a.sc[:, None] + a.og; return np.einsum('nij,nj->ni', R[:, :, :3], p) + R[:, :, 3]
    def move(s, sh, q, scale=None):
        """bones relative to a new origin that lies sh beside the old one: words for the script q and the matrices"""
        for adr, w, ix in s.L:
            d = w[:, 4:].reshape(-1).copy(); v = F32(d[ix]).reshape(-1, 3) - sh; d[ix] = U32(v.reshape(-1)); z = w.copy(); z[:, 4:] = d.reshape(-1, 32); q.M(adr, z.astype('>u4').tobytes())
        M = s.M0.copy(); M[:, :, 3] = f32(M[:, :, 3] - sh); return M
def dirv(r): v = r.normal(size=3); return v / np.linalg.norm(v)
def cams(lab, n, r, offs, far=0.0, zoom=True):
    """n cameras: aim at a random corner of a random surface"""
    a = lab.a; O = []
    for i in range(n):
        k = r.integers(len(a.S)); v = lab.c0[r.integers(a.n0[k], a.n0[k + 1])]; kind = r.integers(8); d = [r.uniform(0, 4), r.uniform(3, 9), r.uniform(4, 16), r.uniform(10, 40), r.uniform(30, 120), r.uniform(100, 600), r.uniform(600, 4000), r.uniform(4000, 20000)][kind]
        dr = dirv(r); e = v - d * dr; aim = dr + r.normal(size=3) * (.0 if r.random() < .3 else .25); yaw = math.degrees(math.atan2(aim[1], aim[0])); pitch = -math.degrees(math.atan2(aim[2], math.hypot(aim[0], aim[1]))); roll = 0.0 if r.random() < .5 else r.uniform(-180, 180); z = 1.0 if not zoom or r.random() < .5 else math.exp(r.uniform(-.4, 2.3)); off = offs[r.integers(len(offs))] * dirv(r)
        eye = f32(e + off); org = f32(eye + r.normal(size=3) * (.3 if not far else 0) + (dirv(r) * far if far else 0)); O.append(dict(rec=camera(eye, yaw, pitch, roll, 1.177786 * z, 2.093842 * z), org=org, sh=org - off, d=d, z=z, off=float(np.abs(off).max()), kind=int(kind)))
    return O
def test(lab, C, exe, img, D=0x180000, modes='nz', verbose=True, near2=.1):
    w, a = lab.w, lab.a; s = msim.Script(); w.base(s, open(ME + '/sim/' + img, 'rb').read()); Ms = []
    for c in C: w.one(s, c['rec'], c['org'], D, extra=lambda q: Ms.append(lab.move(c['sh'], q)))
    O, txt, rc = msim.run('', w.regs, s, 'm_' + exe, exe='/tmp/' + exe, env=dict(SECS=600)); assert rc == 0, txt[-1500:]; T = collections.Counter(); bad = []; worst = -1e9
    for i, c in enumerate(C):
        try: X, R, mem = w.lists(O[5 * i:5 * i + 5])
        except AssertionError as e: T['lists not complete: ' + str(e)[:40]] += 1; continue
        g = np.concatenate([removed(x.I, R[k]) if R[k] is not None else np.zeros(x.nt, bool) for k, x in zip(a.id, a.S)]); T['cameras'] += 1; T['removed'] += int(g.sum()); T['triangles'] += len(g); T['memory full'] += sum(R[k] is None for k in a.id) > 0; c379 = fs(c['org'], F32(c['rec'][64:67])); tg = a.T[g]; kg = np.nonzero(g)[0]
        for weapon, near in ((False, 4.0), (True, near2)):
            Cm = chipmat(c['rec'], weapon)
            for mode in modes:
                H = ref.chip(a, Ms[i], Cm, c379, mode); F, P, cr = ref.judge(H, tg, near); T['%s%s front' % ('weapon ' if weapon else '', mode)] += int(F.sum()); T['%s%s pixel' % ('weapon ' if weapon else '', mode)] += int(P.sum())
                for j in np.nonzero(F)[0][:40]: bad.append((i, 'weapon' if weapon else 'figure', mode, bool(P[j]), float(cr[j]), H[tg[j], 3].round(3).tolist(), int(kg[j]), round(c['off']), round(c['d'], 2), round(c['z'], 2)))
    return T, bad
if __name__ == '__main__':
    name, n, seed = ARG[0], int(ARG[1]), int(ARG[2]); exe = ARG[3] if len(ARG) > 3 else 'aob_cull_org'; img = ARG[4] if len(ARG) > 4 else 'cull_org.bin'; offs = [float(x) for x in ARG[5].split(',')] if len(ARG) > 5 else [0.0]; far = float(ARG[6]) if len(ARG) > 6 else 0.0
    lab = Lab(name); r = np.random.default_rng(seed); T = collections.Counter(); B = []; t = time.time()
    while T['cameras'] < n:
        t1, b = test(lab, cams(lab, min(12, n - T['cameras']), r, offs, far), exe, img); T += t1; B += b
    print(name, 'offsets', offs, 'origin beside the eye', far, dict(T), '%.0f s' % (time.time() - t)); B.sort(key=lambda b: -(b[4] if b[4] == b[4] else 0))
    for b in B[:12]: print('  ', b)
