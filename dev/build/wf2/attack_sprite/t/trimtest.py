"""trimtest.py [count] [seed]: test of trimspe.S: the old code of the job against the new one (same bits without a table), and with a table against the rule in trim2.py"""
import subprocess, sys, re, numpy as np, struct
import mktrim
P, b = mktrim.places(); D = mktrim.D; n = bytearray(b)
for a, o, w in P: struct.pack_into('>I', n, a - mktrim.JOB, w)
open(D + 'old.bin', 'wb').write(b); open(D + 'new.bin', 'wb').write(n)
for k in ('old', 'new'):
    rg = '168-420,e60-f20,2ec8-3518' if k == 'old' else '168-420,e60-f20,2ec8-%x' % (mktrim.AT + {l.split()[2]: int(l.split()[0], 16) for l in open(D + 'trimspe.sym')}['PZ'])
    print(k, subprocess.run([sys.executable, '@BO3@/src/spe/spusim.py', D + 'sim_%s.c' % k, '%s%s.bin@4000:%s' % (D, k, rg)], capture_output=True, text=True, cwd=D).stdout.strip()[-200:])
    s = open(D + 'sim_%s.c' % k).read().replace('int run(u32 pc)', 'extern float est(float); int run_%s(u32 pc)' % k); s = re.sub(r'printf\("kein Code bei %#x\\n", pc\); return -1;', 'stopat = pc; return -1;', s); s = s.replace('1.f/gf(', 'est(1.f)/gf(').replace('1.f/sqrtf(', 'est(1.f)/sqrtf('); open(D + 'sim_%s.c' % k, 'w', newline='\n').write(s)
h = open('@BO3@/src/spe/spusim.h').read(); h2 = h.replace('static inline u32 fb(double v) { float f = v; u32 x; memcpy(&x, &f, 4); return x; }', 'static inline u32 fb(double v) { float f = v; u32 x; memcpy(&x, &f, 4); if (fabs((double)f) > fabs(v)) x--; return x; }'); assert h2 != h      # the SPE cuts off instead of rounding
open(D + 'spusim.h', 'w', newline='\n').write(h2)
r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_sprite/t && gcc -O1 -w -I. -o /tmp/atksprite/trimtest trimtest.c sim_old.c sim_new.c -lm && /tmp/atksprite/trimtest %s %s' % (sys.argv[1] if len(sys.argv) > 1 else '2000', sys.argv[2] if len(sys.argv) > 2 else '1')], stdin=subprocess.DEVNULL, capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-2000:])
# with table: the rule in numbers
d = open(D + 'trimtest.out', 'rb').read(); S = 32 + 24 + 32 + 320; N = len(d) // S
def half(h): h = np.asarray(h, np.uint16); return h.view(np.float16).astype(float)
big = 0; cutn = 0; worst = 0; ns = [0, 0, 0]; bad = 0; wu = 0; w2 = 0; marg = []
for i in range(N):
    q = d[i * S:(i + 1) * S]; pv, a, b_, lc, lr, sh, head, _ = struct.unpack_from('<8I', q); C = np.array(struct.unpack_from('<3f', q, 32), float); Gd = np.array(struct.unpack_from('<3f', q, 44), float); tab = np.frombuffer(q, np.uint8, 32, 56).reshape(8, 4).astype(int); A, B = q[88:248], q[248:408]
    F = np.array([head & ~7], np.uint32).view(np.float32)[0].astype(float)
    pos = lambda s: np.array([struct.unpack_from('>3f', s, 40 * j) for j in range(4)], float); uv = lambda s: half([struct.unpack_from('>4H', s, 40 * j + 20) for j in range(4)]).reshape(4, 4)
    PA, PB, UA, UB = pos(A), pos(B), uv(A), uv(B); rest = lambda s: b''.join(s[40 * j + 12:40 * j + 20] + s[40 * j + 28:40 * j + 40] for j in range(4))
    if rest(A) != rest(B): bad += 1; continue
    U = (PA[2] - PA[1]) / 2; V = (PA[0] - PA[1]) / 2; c = (PA[0] + PA[2]) / 2; dep = (c - C) @ Gd; dl = abs(U @ Gd) + abs(V @ Gd); m = F * dep / max(min(np.linalg.norm(U), np.linalg.norm(V)), 1e-9); lim = 0.0498046875
    T = np.minimum(tab[a >> sh & 7], tab[b_ >> sh & 7]); lo, hi = [np.maximum(0, T - (int(min(m * k, 1e6)) + 1)) for k in (1.01, 0.99)]
    ok = False; stay = dl > lim * 1.03 or dep < 0.99; edge = (lim * 0.97 < dl <= lim * 1.03) or 0.99 <= dep <= 1.01; ns[0] += stay; ns[1] += edge
    if min(np.linalg.norm(U), np.linalg.norm(V)) < 1e-6: ns[2] += 1; continue      # no area: nothing is drawn, whatever the corners are
    if stay or edge:
        if A == B: ok = True
        elif stay: bad += 1; print('sprite', i, 'should stay', dl, dep); continue
    if ok: continue
    marg.append(m)
    for t in {tuple(lo), tuple(hi)} | ({tuple(np.maximum(0, T - k)) for k in range(int(min(m * 0.99, 200)) + 1, int(min(m * 1.01, 200)) + 2)}):
        if not any(t):
            if A == B: ok = True; break
            continue
        X = np.array([t[0], 128 - t[1], t[2], 128 - t[3]]) / 128; H0 = np.array([UA[1][0], UA[1][0], UA[1][1], UA[1][1]]); DH = np.array([UA[2][0] - UA[1][0]] * 2 + [UA[0][1] - UA[1][1]] * 2); G0 = np.array([UA[1][2], UA[1][2], UA[1][3], UA[1][3]]); DG = np.array([UA[2][2] - UA[1][2]] * 2 + [UA[0][3] - UA[1][3]] * 2)
        tr = lambda x: (x.astype(np.float32).view(np.uint32) & np.uint32(0xffffe000)).view(np.float32).astype(float); nr = lambda x: ((x.astype(np.float32).view(np.uint32) + np.uint32(0x1000)) & np.uint32(0xffffe000)).view(np.float32).astype(float)
        Nw = tr(H0 + X * DH); R = (Nw - H0) / DH; N2 = nr(G0 + R * DG); W = np.array([[Nw[0], Nw[3], N2[0], N2[3]], [Nw[0], Nw[2], N2[0], N2[2]], [Nw[1], Nw[2], N2[1], N2[2]], [Nw[1], Nw[3], N2[1], N2[3]]])
        if np.abs(W[:, :2] - UB[:, :2]).max() > 0 and np.abs(W[:, :2] - UB[:, :2]).max() > 2 ** -11: continue
        ok = True; cutn += 1; wu += np.abs(W[:, :2] - UB[:, :2]).max() > 0; w2 += np.abs(W[:, 2:] - UB[:, 2:]).max() > 0
        # the place that belongs to the coordinates really written, on the old sprite
        s = (UB[:, 0] - UA[1][0]) / (UA[2][0] - UA[1][0]); t_ = (UB[:, 1] - UA[1][1]) / (UA[0][1] - UA[1][1]); want = PA[1] + np.outer(s, PA[2] - PA[1]) + np.outer(t_, PA[0] - PA[1]); e = np.abs(want - PB).max(); worst = max(worst, e / (np.abs(PA).max() + 1)); break
    if not ok:
        bad += 1
        if bad < 4: print('sprite', i, 'm', m, 'T', T, UA, UB)
print(N, 'sprites with table: wrong', bad, ', not parallel or too near', ns[0], ', at the limit', ns[1], ', without area', ns[2], ', cut', cutn, ', largest error of a place relative to its size %.2e' % worst, '(2^-23 = 1.2e-07), other coordinate than the reference: first picture %d, second picture %d' % (wu, w2), '; margin quartiles', np.percentile(marg, (5, 25, 50, 75, 95)).round(1))
