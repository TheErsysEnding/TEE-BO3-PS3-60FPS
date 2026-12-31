"""full.py exe,... : the camera of one case (check.py number i) in each program: how many surfaces got the list of the game, how much list memory was used, triangles left out"""
import sys, glob, json; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spos import *
lab = Lab('r20'); w, a = lab.w, lab.a; H = []
for f in sorted(glob.glob(ME + '/sim/hits_r20_*_00.json')): H += json.load(open(f))
i = int(ARG[1]); h = H[i]; aim = np.array(h['aim']); eye = f32(np.array(h['eye']) + np.array(h['off'])); rec = camera(eye, math.degrees(math.atan2(aim[1], aim[0])), -math.degrees(math.atan2(aim[2], math.hypot(aim[0], aim[1]))), h['roll'])
for exe in ARG[0].split(','):
    s = msim.Script(); w.base(s, open(ME + '/sim/%s.bin' % exe, 'rb').read()); w.one(s, rec, eye, 0x180000, extra=lambda q: lab.move(eye - np.array(h['off']), q)); O, txt, rc = msim.run('', w.regs, s, 'full', exe='/tmp/aob_' + exe); assert rc == 0, txt[-300:]
    X, R, mem = w.lists(O); full = [k for k in a.id if R[k] is None]; n = sum(x.nt for x, k in zip(a.S, a.id) if R[k] is None); g = sum(int(removed(x.I, R[k]).sum()) for x, k in zip(a.S, a.id) if R[k] is not None); print(exe, 'surfaces with the full list', len(full), 'with', n, 'triangles; list memory', mem, 'bytes; left out in own lists', g)
