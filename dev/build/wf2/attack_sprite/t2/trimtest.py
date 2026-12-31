"""trimtest.py [count] [seed]: test of trimspe.S (second form) on made up sprites: old code of the job against the new one (same bits without a table), and with a table against the rule in numbers (double precision)"""
import subprocess, sys, re, numpy as np, struct
import mktrim
P, b = mktrim.places(); D = mktrim.D; n = bytearray(b)
for a, o, w in P: struct.pack_into('>I', n, a - mktrim.JOB, w)
open(D + 'old.bin', 'wb').write(b); open(D + 'new.bin', 'wb').write(n)
for k in ('old', 'new'):
    rg = '168-420,e60-f20,2ec8-3518' if k == 'old' else '168-420,2ec8-%x' % (mktrim.AT - 4 + {l.split()[2]: int(l.split()[0], 16) for l in open(D + 'trimspe.sym')}['AABB'])
    print(k, subprocess.run([sys.executable, '@BO3@/src/spe/spusim.py', D + 'sim_%s.c' % k, '%s%s.bin@4000:%s' % (D, k, rg)], capture_output=True, text=True, cwd=D).stdout.strip()[-200:])
    s = open(D + 'sim_%s.c' % k).read().replace('int run(u32 pc)', 'extern float est(float); int run_%s(u32 pc)' % k); s = re.sub(r'printf\("kein Code bei %#x\\n", pc\); return -1;', 'stopat = pc; return -1;', s); s = s.replace('1.f/gf(', 'est(1.f)/gf(').replace('1.f/sqrtf(', 'est(1.f)/sqrtf('); open(D + 'sim_%s.c' % k, 'w', newline='\n').write(s)
h = open('@BO3@/src/spe/spusim.h').read(); h2 = h.replace('static inline u32 fb(double v) { float f = v; u32 x; memcpy(&x, &f, 4); return x; }', 'static inline u32 fb(double v) { float f = v; u32 x; memcpy(&x, &f, 4); if (fabs((double)f) > fabs(v)) x--; return x; }'); assert h2 != h      # the SPE cuts off instead of rounding
open(D + 'spusim.h', 'w', newline='\n').write(h2)
r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_sprite/t2 && gcc -O1 -w -I. -o /tmp/atksprite/trimtest2 trimtest.c sim_old.c sim_new.c -lm && /tmp/atksprite/trimtest2 %s %s' % (sys.argv[1] if len(sys.argv) > 1 else '2000', sys.argv[2] if len(sys.argv) > 2 else '1')], stdin=subprocess.DEVNULL, capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-2000:])
d = open(D + 'trimtest.out', 'rb').read(); S = 40 + 24 + 32 + 320; N = len(d) // S
def half(h): h = np.asarray(h, np.uint16); return h.view(np.float16).astype(float)
def margin(U, V, D_, F3, F):
    z = D_ @ F3; ud, vd = U @ F3, V @ F3; e = (abs(ud) + abs(vd)) / z; Wu = U - ud / z * D_; Wv = V - vd / z * D_; nu, nv, q = Wu @ Wu, Wv @ Wv, abs(Wu @ Wv); h2 = nu * nv * (1 - 2 ** -12) - q * q
    return F * z * (1 + e) * (1 + 2 * e) * np.sqrt((max(nu, nv) + q) / h2) if h2 > 0 else 1e6
cutn = [0, 0]; worst = 0; bad = 0; wu = 0; w2 = 0; marg = [[], []]; C_ = {}
def cnt(x): C_[x] = C_.get(x, 0) + 1
for i in range(N):
    q = d[i * S:(i + 1) * S]; pv, a, b_, lc, lr, head, al, soft, tx_, ty_ = struct.unpack_from('<10I', q); C = np.array(struct.unpack_from('<3f', q, 40), float); Gd = np.array(struct.unpack_from('<3f', q, 52), float); tab = np.frombuffer(q, np.uint8, 32, 64).reshape(8, 4).astype(int); A, B = q[96:256], q[256:416]
    F = np.array([head], np.uint32).view(np.float32)[0].astype(float); tx_, ty_ = np.array([tx_, ty_], np.uint32).view(np.float32).astype(float); F *= max(tx_, ty_ * 16 / 9, .125); rot = head & 31; L1 = head >> 5 & 7; Gd = Gd
    pos = lambda s: np.array([struct.unpack_from('>3f', s, 40 * j) for j in range(4)], float); uv = lambda s: half([struct.unpack_from('>4H', s, 40 * j + 20) for j in range(4)]).reshape(4, 4)
    PA, PB, UA, UB = pos(A), pos(B), uv(A), uv(B); rest = lambda s: b''.join(s[40 * j + 12:40 * j + 20] + s[40 * j + 28:40 * j + 40] for j in range(4))
    if rest(A) != rest(B): bad += 1; print('sprite', i, 'other bytes differ'); continue
    U = (PA[2] - PA[1]) / 2; V = (PA[0] - PA[1]) / 2; c = (PA[0] + PA[2]) / 2; dep = (c - C) @ Gd; s = abs(U @ Gd) + abs(V @ Gd)
    if min(np.linalg.norm(U), np.linalg.norm(V)) < 1e-6: cnt('no area'); continue        # nothing is drawn, whatever the corners are
    lev = min(8 - al.bit_length() if al else 32, L1); ent = lambda x: ((x << rot if rot < 16 else x >> 32 - rot) & 7) + lev; T = np.minimum(tab[ent(a)], tab[ent(b_)])
    lim = 0.0498046875; flat = s < lim and dep > 1; free = soft == 0 and dep - s > 20
    close = (lim * 0.97 < s < lim * 1.03 and dep > .99) or (0.99 <= dep <= 1.01 and s < lim * 1.03) or (soft == 0 and abs(dep - s - 20) < 0.01)
    m = margin(U, V, c - C, Gd, F) if flat or free or close else 0
    if not (flat or free):
        if A == B: cnt('stays: not parallel, ' + ('soft edge' if soft else 'near')); continue
        if not close: bad += 1; print('sprite', i, 'should stay', s, dep, soft); continue
    elif close and A == B: cnt('at the limit'); continue
    marg[not flat].append(m); ok = False; e0 = max(0.01, 1e-6 * (np.abs(PA).max() / min(np.linalg.norm(U), np.linalg.norm(V)))) if flat else 0.02
    for k in range(int(min(m * (1 - e0), 300)) + 1, int(min(m * (1 + e0), 300)) + 2):
        t = np.maximum(0, T - k)
        if not any(t):
            if A == B: ok = True; cnt('nothing to cut'); break
            continue
        X = np.array([t[0], 128 - t[1], t[2], 128 - t[3]]) / 128; H0 = np.array([UA[1][0], UA[1][0], UA[1][1], UA[1][1]]); DH = np.array([UA[2][0] - UA[1][0]] * 2 + [UA[0][1] - UA[1][1]] * 2); G0 = np.array([UA[1][2], UA[1][2], UA[1][3], UA[1][3]]); DG = np.array([UA[2][2] - UA[1][2]] * 2 + [UA[0][3] - UA[1][3]] * 2)
        tr = lambda x: (x.astype(np.float32).view(np.uint32) & np.uint32(0xffffe000)).view(np.float32).astype(float); nr = lambda x: ((x.astype(np.float32).view(np.uint32) + np.uint32(0x1000)) & np.uint32(0xffffe000)).view(np.float32).astype(float)
        Nw = tr(H0 + X * DH); R = (Nw - H0) / DH; N2 = nr(G0 + R * DG); W = np.array([[Nw[0], Nw[3], N2[0], N2[3]], [Nw[0], Nw[2], N2[0], N2[2]], [Nw[1], Nw[2], N2[1], N2[2]], [Nw[1], Nw[3], N2[1], N2[3]]])
        if np.abs(W[:, :2] - UB[:, :2]).max() > 2 ** -11: continue
        ok = True; cutn[not flat] += 1; wu += np.abs(W[:, :2] - UB[:, :2]).max() > 0; w2 += np.abs(W[:, 2:] - UB[:, 2:]).max() > 0
        # the place that belongs to the coordinates really written, on the old sprite
        s_ = (UB[:, 0] - UA[1][0]) / (UA[2][0] - UA[1][0]); t_ = (UB[:, 1] - UA[1][1]) / (UA[0][1] - UA[1][1]); want = PA[1] + np.outer(s_, PA[2] - PA[1]) + np.outer(t_, PA[0] - PA[1]); e = np.abs(want - PB).max(); worst = max(worst, e / (np.abs(PA).max() + 1)); break
    if not ok:
        bad += 1
        if bad < 6: print('sprite', i, 'm', m, 'T', T, 'flat', flat, 'dep', dep, 's', s, '\n', UA, '\n', UB)
print(N, 'sprites with table: WRONG', bad, '; cut: parallel %d, not parallel %d;' % tuple(cutn), C_, '; largest error of a place relative to its size %.2e' % worst, '(2^-23 = 1.2e-07), other coordinate than the reference: first picture %d, second picture %d' % (wu, w2)); print('margins 5 25 50 75 95 percent: parallel', np.percentile(marg[0], (5, 25, 50, 75, 95)).round(1), 'not parallel', np.percentile(marg[1] or [0], (5, 25, 50, 75, 95)).round(1))
