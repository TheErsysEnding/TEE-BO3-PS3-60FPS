"""fig.py: all figures (bones, surfaces, corners, triangles) of the picture before in a snapshot, exact matrices for any camera, script for the culling program, reader of its lists.
World(name) ; camera(eye, dir, up/roll, fov) -> 336 byte record like the game's ; chipmat(record, weapon) -> c372..c375 like the job writes them, bit for bit (weapmat.py)"""
import sys, struct, math; O_ = '@BO3@/build/wf2/order'; ME = '@BO3@/build/wf2/attack_order_b'
for p in (O_, ME):
    if p not in sys.path: sys.path.insert(0, p)
import numpy as np, snap, msim, simlib
from spu import *
HEAD, TABLE, ROOM = 0x36fb00, 0x371b00, 0x379b00; MARK = 0x0c0a11ed; P32 = simlib.P32
f32 = lambda v: np.float64(np.float32(v))
def rowmat(v, M): return fa(fma(v[2], M[2], fm(v[0], M[0])), fma(v[3], M[3], fm(v[1], M[1])))
def chipmat(rec, weapon=False):
    """c372..c375 (4 x 4 values of 24 bits) out of a camera record (84 words)"""
    F = F32(rec); V, P, R = F[:16].reshape(4, 4), F[16:32].reshape(4, 4).copy(), F[32:48].reshape(4, 4)
    if weapon: P[3, 2] = F[0x134 // 4]; R = np.stack([rowmat(V[i], P) for i in range(4)])
    return np.concatenate([R[:3], rowmat(np.append(F[64:67], 1.0), R)[None]])
def camera(eye, yaw, pitch, roll, fx=1.177786, fy=2.093842, near=4.0, wnear=.1, base=None):
    """camera record: rows like the game: world -> x right, y up, z forward (w = forward distance); angles in degrees"""
    cy, sy, cp, sp, cr, sr = [f(math.radians(a)) for a in (yaw, pitch, roll) for f in (math.cos, math.sin)]
    fw = np.array([cp * cy, cp * sy, -sp]); rt = np.array([sy, -cy, 0.0]); up = np.cross(rt, fw); r2 = cr * rt + sr * up; u2 = cr * up - sr * rt; e = f32(eye)
    V = np.zeros((4, 4)); V[:3, 0], V[:3, 1], V[:3, 2] = r2, u2, fw; V[3] = [-e @ r2, -e @ u2, -e @ fw, 1]; V = f32(V)
    P = np.zeros((4, 4)); P[0, 0], P[1, 1], P[2, 3], P[3, 2] = fx, fy, 1.0, near; P = f32(P); VP = np.zeros((4, 4))
    for i in range(4):
        for j in range(4): VP[i, j] = f32(f32(f32(V[i, 0] * P[0, j]) + V[i, 1] * P[1, j]) + f32(f32(V[i, 2] * P[2, j]) + V[i, 3] * P[3, j]))      # the main program rounds to nearest
    w = np.zeros(84, np.uint32) if base is None else base.copy(); w[:16] = U32(V.reshape(-1)); w[16:32] = U32(P.reshape(-1)); w[32:48] = U32(VP.reshape(-1)); w[64:68] = U32(np.append(e, 1.0)); w[0x134 // 4] = U32([wnear])[0]; w[0x138 // 4] = U32([near])[0]; return w
class Surf: pass
class World:
    def __init__(s, name):
        s.name = name; m = s.m = snap.S(name); cur = m.u(0xe0be58); fd = s.fd = {0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}[cur]; pool = s.pool = m.u(fd + 0xca508); s.pic = m.u(fd + 0xca60c); s.used = m.u(fd + 0xda268)
        s.org = [m.f(0x2552200 + 0x11c + 4 * i) for i in range(3)]; s.rec = m.arr(fd + 0x85000, 84).astype(np.uint32); used = m.u(fd + 0xca614); A = m.arr(fd, used // 4 + 16).astype(np.int64); E = []; i = 0
        while i < used // 4 - 9:
            w = int(A[i]); p = int(A[i + 1]); nb = int(A[i + 3]) >> 16 & 255
            if 0 <= w < 0x80000 and w % 128 == 0 and 0x30000000 <= p < 0x3a000000 and p % 16 == 0 and nb and int(m.u(p + 20)) & 0x80 and m.u(p + 48) >> 28 == 3: E.append((4 * i, w, p, nb)); i += 9
            else: i += 1
        F = []
        for e in E:
            if F and F[-1][-1][0] + 36 == e[0] and 0 <= e[1] - F[-1][-1][1] <= 48 * F[-1][-1][3] + 127 and max(e[1] + 48 * e[3], 0) - F[-1][0][1] <= 0x2900: F[-1].append(e)
            else: F.append([e])
        s.F = F; s.S = []
        for k, f in enumerate(F):
            off = f[0][1]; ln = max(e[1] + 48 * e[3] for e in f) - off; q = np.frombuffer(m.arr(pool + ROOM + (off >> 7) * 144, 36 * ((ln + 127) >> 7)).tobytes(), '>u4').reshape(-1, 36)[:, 4:].reshape(-1).astype(np.uint32)
            for e in f:
                x = Surf(); x.fig = k; x.ent, x.mat, x.adr, x.nb = e; x.slot = x.ent >> 5; w = m.arr(x.adr, 28).astype(np.uint32); b = m.arr(int(w[12]), 20).astype(np.uint32); x.fl = int(w[5]); x.nv, x.nt = int(w[6]) >> 16, int(w[6]) & 0xffff
                x.org = F32(w[:3]); x.scale = F32(w[3:4])[0]; x.cnt = [int(w[15]) >> 16, int(w[15]) & 0xffff, int(w[16]) >> 16, int(w[16]) & 0xffff]; a = int(w[10]); p, ww = int(b[13]), int(b[15])
                if x.fl & 0x400: ix = a - 0xc0000000 if a >> 30 == 3 else (a - 0x30000000) | 0x80000000
                else: ix = (a + int(b[16])) & 0xffffffff
                x.on = bool((ix & p & ww) >> 31); x.M = q[(x.mat - off) // 4:(x.mat - off) // 4 + 12 * x.nb].reshape(-1, 3, 4)
                if x.on:
                    x.P = m.arr((p & 0x7fffffff) + 0x30000000 + int(w[8]), 8 * x.nv, '>i2').reshape(-1, 8)[:, :3].astype(np.float64); W = m.arr((ww & 0x7fffffff) + 0x30000000 + 8 * int(w[17]), 8 * x.nv, 'u1').reshape(-1, 8); x.W, x.B = W[:, :4].astype(np.float64), W[:, 4:].astype(np.int64); x.I = m.arr((ix & 0x7fffffff) + 0x30000000, 3 * x.nt, '>u2').reshape(-1, 3).astype(np.int64)
                s.S.append(x)
        s.regs = simlib.regions('snap', name)
    def base(s, sc, cull, bones=None):
        """everything that is the same for all cameras: program, command, notes"""
        m = s.m; sc.L(0, bytes(0x40000)); sc.L(0x1d000, cull + bytes(-len(cull) % 16)); t = m.arr(0x2552200, 216).copy(); t[90] = s.fd; sc.L(94976, t.tobytes()); sc.L(0x19c50, P32(94976, 0, 0, 0)); sc.L(0x19c00, P32(0x17180, 0, 0, 0)); c = bytearray(0xe0); struct.pack_into('>I', c, 52, MARK); sc.L(0x17180, bytes(c))
        n = len(s.F); bits = [0] * 8
        for k in range(n): bits[k >> 5] |= 0x80000000 >> (k & 31)
        sc.M(s.pool + HEAD, P32(s.pic, s.pic, 0, n, 0, 0, 0, 0, *bits)); sc.M(s.pool + TABLE, P32(0x20000) * 0x2000)
        for k, f in enumerate(s.F):
            off = f[0][1]; ln = max(e[1] + 48 * e[3] for e in f) - off; sc.M(s.pool + HEAD + 0x100 + 32 * k, P32(s.fd + f[0][0], len(f), s.pool + ROOM + (off >> 7) * 144, off, ln) + struct.pack('>3f', *s.org))
    def one(s, sc, rec, org=None, D=0x60000, extra=None):
        """one camera (own copy of the process)"""
        q = msim.Script(); q.M(s.fd + 0x85000, np.asarray(rec, '>u4').tobytes()); q.M(s.pool + HEAD + 0x80, np.asarray(rec[32:48], '>u4').tobytes() + np.asarray(rec[64:68], '>u4').tobytes())
        if org is not None:
            for k in range(len(s.F)): q.M(s.pool + HEAD + 0x100 + 32 * k + 20, struct.pack('>3f', *org))
        if extra: extra(q)
        q.R(0, 0x3fffc); q.R(1, 0x3f400, 0x8000); q.R(3, 0x17700); q.R(4, 0); q.R(5, 0); q.X(0x1d020, None, 200); q.D(s.pool + HEAD, 64); q.D(s.pool + TABLE, 0x8000); q.D(s.pool + s.used, D); q.D(s.fd + 0xda260, 16)
        sc.b += b'\0' + P32(ord('F'), len(q.b)) + q.b; sc.want += q.want
    def lists(s, O):
        """answers of one camera -> cycles, list per surface: None (list of the game) or triangle array"""
        X, h, tab, mem, al = O[0][2], struct.unpack('>5I', O[1][2][:20]), np.frombuffer(O[2][2], '>u4'), np.frombuffer(O[3][2], '>u4'), struct.unpack('>4I', O[4][2]); assert h[0] == h[1] == s.pic and h[4] == h[3] and not h[2], h; assert al[2] - s.used <= len(O[3][2]), 'more memory than dumped'; b0 = s.pool + s.used; R = []
        for x in s.S:
            w = int(tab[x.slot])
            if w == 0x20000: R.append(np.zeros((0, 3), np.int64)); continue
            assert w & 0xe0000003 == 0x20000000, hex(w); a = 0x30000000 + (w & 0x1ffffffc); c = mem[(a - b0) // 4:]; assert c[0] == 0x41714 and c[2] == 0x8181c and c[5] == 0x41808 and c[6] == 5; ad, ty = int(c[3]), int(c[4]); n = int(c[7]) >> 18 & 0x7ff; r = [(int(q) & 0xffffff, (int(q) >> 24) + 1) for q in c[8:8 + n]]; assert c[8 + n] == 0x41808 and c[10 + n] == 0x20000; t = 0
            for f, z in r: assert f == t; t += z
            e = (0x30000000 if ty & 1 else 0xc0000000) + ad
            if b0 <= e < b0 + len(O[3][2]): R.append(np.frombuffer(O[3][2], '>u2', t, e - b0).reshape(-1, 3).astype(np.int64))
            else: assert t == 3 * x.nt; R.append(None)
        return X, R, al[2] - s.used
def removed(I, K):
    """mask of the triangles of I that are missing in K (K is a part of I in the same order)"""
    if len(K) == len(I): assert (K == I).all(); return np.zeros(len(I), bool)
    key = lambda t: t[:, 0] << 32 | t[:, 1] << 16 | t[:, 2]; a, b = key(I).tolist(), key(K).tolist(); g = np.ones(len(I), bool); j = 0
    for i, v in enumerate(a):
        if j < len(b) and b[j] == v: g[i] = False; j += 1
    assert j == len(b), 'the new list is not a part of the old one'; return g
