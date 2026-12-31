"""check.py exe,exe... : the cases that hunt.py found (sim/hits_*.json: one real triangle, one camera) through the real culling programs in the emulator: is the triangle in the list, and what does the chip paint of it?"""
import sys, glob, json; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spos import *
lab = Lab('r20'); w, a = lab.w, lab.a; H = []
for f in sorted(glob.glob(ME + '/sim/hits_r20_*_00.json')): H += [dict(h, file=f.split('hits_r20_')[1][:-8]) for h in json.load(open(f))]
C = []
for h in H:
    aim = np.array(h['aim']); eye = f32(np.array(h['eye']) + np.array(h['off'])); rec = camera(eye, math.degrees(math.atan2(aim[1], aim[0])), -math.degrees(math.atan2(aim[2], math.hypot(aim[0], aim[1]))), h['roll']); C.append(dict(rec=rec, org=eye.copy(), sh=eye - np.array(h['off'])))
print(len(H), 'cases'); T = {}
for exe in ARG[0].split(','):
    s = msim.Script(); w.base(s, open(ME + '/sim/%s.bin' % exe, 'rb').read()); Ms = []
    for c in C: w.one(s, c['rec'], c['org'], 0x180000, extra=lambda q: Ms.append(lab.move(c['sh'], q)))
    O, txt, rc = msim.run('', w.regs, s, 'check', exe='/tmp/aob_' + exe, env=dict(SECS=600)); assert rc == 0, txt[-500:]
    for i, h in enumerate(H):
        X, R, mem = w.lists(O[5 * i:5 * i + 5]); k = int(np.searchsorted(a.t0, h['t'], side='right')) - 1; x = a.S[k]; l = R[a.id[k]]; gone = bool(removed(x.I, l)[h['t'] - a.t0[k]]) if l is not None else False; cl = ref.chip(a, Ms[i], chipmat(C[i]['rec'], h['weapon']), fs(C[i]['org'], F32(C[i]['rec'][64:67]))); F, P, cr = ref.judge(cl, a.T[h['t']:h['t'] + 1], .1 if h['weapon'] else 4.0); T.setdefault(i, []).append(gone); g = np.concatenate([removed(x.I, R[q]) if R[q] is not None else np.zeros(x.nt, bool) for q, x in zip(a.id, a.S)]); h.setdefault('n', []).append(int(g.sum())); h['chip2'] = (bool(F[0]), bool(P[0]), round(float(cr[0]), 2))
for i, h in enumerate(H): print('%-14s eye (%.0f, %.0f, %.0f) triangle %d of the scene, %s: chip paints it: %s, a sample point: %s, area*2 %.2f px' % (h['file'], *F32(C[i]['rec'][64:67]), h['t'], 'weapon' if h['weapon'] else 'figure', *h['chip2']), '| left out by', {e: g for e, g in zip(ARG[0].split(','), T[i])}, 'triangles left out', h['n'])
