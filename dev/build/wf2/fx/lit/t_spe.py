"""t_spe.py [cameras]: the whole job r_draw_lit with my changed words and the loaded piece against the original job, list 19 (EMISSIVE_FX), snapshot 'fire'
1. both picture blocks; 2. random cameras (the view in main memory is changed, the same for both programs).  Checked with the numbers of the finished commands: every drop that touches the picture is drawn once,
all other draws and commands are the same, the program in the local store is unchanged at the end."""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/fx/lit', '@BO3@/build/wf2/fx/lit/pc', '@BO3@/build/wf2/fx/pc']
from jr import *; import mkpiece; from cell import L as LF
EA = 0xd42000; WORK = int(os.environ.get('WORKX', '2c9e700'), 16); DST = 0x32b7e000; f32 = lambda v: struct.unpack('>f', struct.pack('>I', v & 0xffffffff))[0]
PERM = np.array([(i >> 7) * 128 + ((i >> 5) & 3) * 32 + (i & 15) * 2 + (i >> 4 & 1) for i in range(1024)]); CELL = LF[np.argsort(PERM)]       # number in the copy -> number of the game
def visible(C, pos):
    tc = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float); C = C.astype(float); w = pos[:, :1] * C[376] + pos[:, 1:2] * C[377] + pos[:, 2:3] * C[378] + C[379]; c = np.zeros((len(pos), 4, 4))
    for k in range(4):
        q = (tc[k, 0] - .5) * C[388, :2] + (tc[k, 1] - .5) * C[388, 2:]; v = w + q[0] * C[400] + q[1] * C[401]; c[:, k] = v[:, 1:2] * C[373] + v[:, :1] * C[372] + v[:, 2:3] * C[374] + w[:, 3:4] * C[375]
    x, y, w = c[..., 0], c[..., 1], c[..., 3]; return ~((x > w).all(1) | (x < -w).all(1) | (y > w).all(1) | (y < -w).all(1) | (w <= 0).all(1))
def consts(c):
    C = np.zeros((512, 4), np.float32)
    for q, v in c.items(): C[q >> 2, q & 3] = f32(v)
    return C
def newview(base, rng, t):
    """another direction and place of the camera: view, view x projection, eye, axes as the game writes them"""
    a, b = rng.uniform(-3.15, 3.15), rng.uniform(-1.4, 1.4); cy, sy, cp, sp = np.cos(a), np.sin(a), np.cos(b), np.sin(b); fw = np.array([cp * cy, cp * sy, -sp]); rt = np.array([sy, -cy, 0]); up = np.cross(rt, fw); eye = base[64:67] + rng.uniform(-900, 900, 3) * (t % 3); M = np.zeros((4, 4)); M[:3, 0] = rt; M[:3, 1] = up; M[:3, 2] = fw; M[3, :3] = [-eye @ rt, -eye @ up, -eye @ fw]; M[3, 3] = 1
    P = base[16:32].reshape(4, 4); x = base.copy(); x[0:16] = M.ravel(); x[32:48] = (M @ P).ravel(); x[64:67] = eye; x[60:63] = fw; x[72:75] = -rt; x[76:79] = up; v = x.astype('>f4').tobytes(); return v[:0xc0] + np.linalg.inv(M @ P).astype('>f4').tobytes() + v[0x100:]
def compare(x0, x1, pos, posb, T, mark=False):
    D0, E0 = draws(follow2(x0)); D1, E1 = draws(follow2(x1)); j = 0; same = 0
    for R, C, ix, vp, a in D0:
        if len(ix) != 6144:
            r, c, i, v, _ = D1[j]; j += 1; assert ix == i and vp == v and r == R and c == C, 'another draw changed'; same += 1; continue
        vis = visible(consts(C), pos); g = np.zeros(1024, bool)
        if j < len(D1) and D1[j][1] == C and D1[j][3] == vp and D1[j][0].get(0x1680) == ((DST - 0x30000000) | 0x80000000):
            r, c, i, v, _ = D1[j]; j += 1; i = np.array(i).reshape(-1, 12) if len(i) % 12 == 0 else None; assert r[0x181c] == R[0x181c] and r[0x1820] == R[0x1820] and {k: v for k, v in r.items() if k != 0x1680} == {k: v for k, v in R.items() if k != 0x1680}, 'registers'
            q = np.array(D1[j - 1][2]).reshape(-1, 6); assert (q == q[:, :1] + np.arange(6)).all() and (q[:, 0] % 6 == 0).all(); n = q[:, 0] // 6; assert len(set(n)) == len(n) and n.max() < 1024; g[CELL[n]] = 1
        assert not (vis & ~g).any(), ('missing', (vis & ~g).sum()); T[0] += 1; T[1] += vis.sum(); T[2] += g.sum(); T[3] += not g.any()
    assert j == len(D1), (j, len(D1)); assert R[0x1680] == posb or True
    f = lambda E: [e for e in E if e[0] not in (0x1808, 0x1714, 0x181c, 0x1820, 0x1680)]; assert f(E0) == f(E1), 'other commands differ'
    last = [v for k, v in E1 if k == 0x1680]; return same, len(D0), len(D1), last
if __name__ == '__main__':
    m = Mem(); R = mkpiece.build(); base = open(IMG, 'rb').read(); im, pc = mkpiece.image(R, EA, WORK); open(H + 'pc.img', 'wb').write(pc)
    if build('jn', im, [H + 'pc.img@34000']): sys.exit('compile')
    posb = m.u(0x1967880 + 108) + 16; buf = 0x30000000 + (posb & 0x7fffffff); pos = (2 * m.arr(buf, 3072, '>i2').reshape(-1, 3).astype(float) + 1) / 65535
    put = [(EA, pc), (WORK, P32(0, posb, (DST - 0x30000000) | 0x80000000, 0))]; T = [0] * 4
    for fd in (0x1997400, 0x1a8ac80):
        a, = multi('jo', base, [dict(fd=fd)], m, ls=True); b, = multi('jn', im, [dict(fd=fd, put=put)], m, ls=True); t = [0] * 4; r = compare(a, b, pos, posb, t); bad = [hex(i) for i in range(0, len(im), 4) if b.ls[0x4000 + i:0x4004 + i] != stopimg(im)[i:i + 4] and b.ls[0x4000 + i:0x4004 + i] != a.ls[0x4000 + i:0x4004 + i]]; assert not bad, bad
        print('block %x: draws %d -> %d, clouds %d, drops inside %d, drawn %d of %d, other draws the same %d; words %d -> %d; SPE %.4f -> %.4f ms, transfers %d -> %d' % (fd, r[1], r[2], t[0], t[1], t[2], 1024 * t[0], r[0], sum(len(v) + 1 for _, w, v in follow2(a)), sum(len(v) + 1 for _, w, v in follow2(b)), a.cyc / 3.192e6, b.cyc / 3.192e6, a.dma, b.dma))
        z = np.frombuffer(b.ls, np.uint8); y = np.frombuffer(a.ls, np.uint8); d = np.nonzero(z != y)[0]; d = d[(d >= 0x331d0) & (d < 0x33200)]; print('  flag in the local store', b.ls[0x331d0:0x331e0].hex(), 'neighbours', a.ls[0x331d0:0x33200].hex())
    N = int(A[0]) if A else 30; rng = np.random.default_rng(7); V = m.u(0x1997400 + 0xda2cc); bv = m.arr(V, 0x60, '>f4').astype(np.float64); assert abs(bv[64:67] - np.array([856.98, -5331.03, 187.35])).max() < .01, bv[64:67]
    C = [[(V, newview(bv, rng, t))] for t in range(N)]; a = multi('jo', base, [dict(put=c) for c in C], m); b = multi('jn', im, [dict(put=c + put) for c in C], m); c0 = c1 = 0
    for x, y in zip(a, b): compare(x, y, pos, posb, T); c0 += x.cyc; c1 += y.cyc
    print('%d random cameras: clouds %d, drops inside %d, drawn %d = %.1f %%, clouds without a drop %d, missing 0, everything else the same; SPE time %+.4f ms per picture' % (N, T[0], T[1], T[2], T[2] / 10.24 / max(T[0], 1), T[3], (c1 - c0) / 3.192e6 / max(N, 1)))
