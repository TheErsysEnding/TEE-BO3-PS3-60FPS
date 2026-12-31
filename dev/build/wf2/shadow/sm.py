"""sm.py: reads the draws of a drawing step out of a recorded picture with all constants, and the memory behind them (recording + memory snapshot). Used by the other scripts of this folder.
M(rec) = memory; draws(m, steps) = list of D objects; D.pos() = finished vertex positions (clip space), D.tri = index triples"""
import sys, struct, mmap, json, os, numpy as np
sys.path.insert(0, '@BO3@/src')
L = '@BO3@/logs/'; NAMES = [n for a, n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]
class M:
    """rec: 'hf0' (zm6 recording, main memory from the snapshot r20) or 'frame1' (everything in one file)"""
    def __init__(s, rec, snap='r20'):
        p = L + 'zm6/%s.cmd' % rec; p = p if os.path.exists(p) else L + 'snap/%s/frame.cmd' % rec; f = open(p, 'rb'); d = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); s.h = struct.unpack_from('>16I', d, 0); o = 64; s.R = []; s.full = 'frame.cmd' in p; s.nrec = 0
        while o + 8 <= len(d): a, n = struct.unpack_from('>2I', d, o); s.R.append((a, n, d, o + 8)); o += 8 + n
        if not s.full or s.R[0][1] < 0x9d00000:               # frame1 ends at 39300000, static map data behind it is the same in r20
            f = open(L + 'snap/%s/mem.bin' % snap, 'rb'); e = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            s.nrec = len(s.R)
            for r in json.load(open(L + 'snap/%s/snap.json' % snap))['regions']: s.R.append((int(r[0], 16), r[1], e, r[3]))
        s.base = s.h[4]
    def loc(s, a, n=4):
        for r in s.R:                                        # the recording comes first, then the snapshot
            if r[0] <= a and a + n <= r[0] + r[1]: return r[2], r[3] + a - r[0]
        return None, 0
    def u(s, a):
        d, o = s.loc(a); return None if d is None else struct.unpack_from('>I', d, o)[0]
    def arr(s, a, n, t):
        t = np.dtype(t); d, o = s.loc(a, n * t.itemsize); return None if d is None else np.frombuffer(d, t, n, o)
def ea(m, off, main): return (0x30000000 if main else 0xc0000000) + off
def walk(m, start, maxn=9000000):
    a = start; ret = []; n = 0
    while n < maxn:
        n += 1; w = m.u(a)
        if w is None: yield a, 'FEHLT', (); return
        if w & 0xe0000003 == 0x20000000:
            t = m.base + (w & 0x1ffffffc)
            if t == a: yield a, 'WARTET', (); return
            a = t; continue
        if w & 3 == 1: a = m.base + (w & 0xfffffffc); continue
        if w & 3 == 2: ret.append(a + 4); t = m.base + (w & 0x1ffffffc); yield a, 0x20001, (t,); a = t; continue
        if w == 0x20000:
            if not ret: yield a, 'RETURN?', (); return
            a = ret.pop(); continue
        c = w >> 18 & 0x7ff
        if not c: a += 4; continue
        d, o = m.loc(a + 4, 4 * c); yield a, w & 0xfffc | (0x10000 if w & 0x40000000 else 0), struct.unpack_from('>%dI' % c, d, o) if d is not None else (0,) * c; a += 4 + 4 * c
def frame_start(m):
    base, slot = m.h[14], m.h[15]; want = struct.pack('>II', 0x00041800, 0x01000000 | (base + slot * 2 * len(NAMES) + 2) << 4); H = []
    for b, n, d, o in m.R[:1 if m.full else m.nrec or None]:
        if b < 0x30000000 or b >= 0x3a000000: continue
        k = d.find(want, o, o + n)
        while k >= 0: H.append(b + k - o); k = d.find(want, k + 1, o + n)
    return H
class D: pass
def draws(m, steps, start=None):
    """all draws of the wanted steps with state: G registers, C constants (512 x 4 floats, copy only when changed), vp = address of the program list called last, R = list of (first, count)"""
    if start is None:
        best = None
        for h in frame_start(m):
            n = sum(1 for x in walk(m, h))
            if best is None or n > best[0]: best = (n, h)
        start = best[1]
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; G = {}; C = np.zeros((512, 4), np.uint32); cc = None; ld = 0; O = []; cur = None; vp = 0; bones = 0; bcall = 0; lastcall = 0; k_ = 0; vpc = []; vpl = {}
    for a, me, V in walk(m, start):
        if isinstance(me, str): O.append((a, me)); break
        if me == 0x20001: lastcall = V[0]; continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k in (1, 3): break
                else: st.append(k >> 1); k_ = 0
                continue
        if me == 0x1efc:
            p = V[0]; C.reshape(-1)[4 * p:4 * p + len(V) - 1] = V[1:]; cc = None; G[me] = p; ld = 4 * p + len(V) - 1
            if p < 0x170: bcall = lastcall
            continue
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i
            if x == 0x1808:
                if v: cur = D(); cur.prim = v; cur.R = []; cur.idx = True; cur.addr = a
                elif cur is not None:
                    if st and st[-1] in steps:
                        if cc is None: cc = C.copy()
                        cur.G = dict(G); cur.C = cc; cur.vp = vp; cur.step = st[-1]; cur.no = k_; cur.m = m; cur.bcall = bcall; O.append(cur)
                    k_ += 1; cur = None
            elif x == 0x1824: cur.R.append((v & 0xffffff, (v >> 24) + 1))
            elif x == 0x1814: cur.R.append((v & 0xffffff, (v >> 24) + 1)); cur.idx = False
            elif x == 0x1d94:
                if st and st[-1] in steps: c = D(); c.prim = 0; c.clear = v; c.G = dict(G); c.step = st[-1]; c.addr = a; c.R = []; O.append(c)
            elif 0x1f00 <= x < 0x1f80: C.reshape(-1)[ld % 2048] = v; ld += 1; cc = None
            elif 0xb80 <= x < 0xc00: vp = lastcall if lastcall else vp
            else: G[x] = v
    return O
def f32(x): return struct.unpack('>f', struct.pack('>I', x & 0xffffffff))[0]
def indices(d):
    """index numbers of a draw as one array"""
    if not d.idx: return np.concatenate([np.arange(f, f + n) for f, n in d.R]).astype(np.int64)
    off = d.G[0x181c]; fm = d.G[0x1820]; big = not fm & 0x10; b = ea(d.m, off & 0x7fffffff, fm & 1); O = []
    for f, n in d.R:
        x = d.m.arr(b + f * (4 if big else 2), n, '>u4' if big else '>u2')
        if x is None: return None
        O.append(x.astype(np.int64))
    return np.concatenate(O)
TY = {1: ('>i2', 2), 2: ('>f4', 4), 3: ('>f2', 2), 4: ('u1', 1), 5: ('>i2', 2), 7: ('u1', 1)}
def attr(d, k, I):
    """attribute k of the vertices with the numbers I: n x 4 floats"""
    f = d.G.get(0x1740 + 4 * k, 2); o = d.G.get(0x1680 + 4 * k, 0); n = f >> 4 & 15; s = f >> 8 & 255; t = f & 15
    R = np.zeros((len(I), 4), np.float32); R[:, 3] = 1
    if not n: return R
    b = ea(d.m, o & 0x7fffffff, o >> 31); dt, z = TY[t]; lo, hi = int(I.min()), int(I.max()); raw = d.m.arr(b + lo * s, (hi - lo) * s + n * z, 'u1')
    if raw is None: return None
    p = ((I - lo) * s)[:, None] + np.arange(n * z)[None]; q = raw[p].reshape(len(I), -1).tobytes(); v = np.frombuffer(q, dt).reshape(len(I), n).astype(np.float32)
    if t == 4: v = v / np.float32(255)
    if t == 1: v = np.maximum(v / np.float32(32767), -1)
    R[:, :n] = v; return R
SKIN = {}
def skinned(d): return d.G.get(0x1ff0, 0) >> 14 & 1 == 1 if False else (d.G.get(0x1740 + 56, 2) >> 4 & 15) > 0
def world(d, I):
    """world positions of the vertices I (static: matrix c376..379 after unpacking with c392; figures: blend of the bones in c0...)"""
    c = d.C.astype('>u4').tobytes(); c = np.frombuffer(c, '>f4').astype(np.float32).reshape(512, 4); v = attr(d, 0, I)
    if v is None: return None
    p = v[:, :3] * c[392, 3] + c[392, :3]
    if skinned(d):
        w = attr(d, 14, I); b = attr(d, 15, I).astype(np.int64) * 3; r = np.zeros((len(I), 3, 4), np.float32)
        if b.max() > 371: return None                         # not the right data behind the commands (moving memory)
        for k in range(4):
            for q in range(3): r[:, q] += w[:, k:k + 1] * c[b[:, k] + q]
        return np.stack([(r[:, q, :3] * p).sum(1) + r[:, q, 3] for q in range(3)], 1)
    return p[:, 0:1] * c[376, :3] + p[:, 1:2] * c[377, :3] + p[:, 2:3] * c[378, :3] + c[379, :3]
def vpm(d):
    c = d.C[372:376].astype('>u4').tobytes(); return np.frombuffer(c, '>f4').astype(np.float32).reshape(4, 4)
def clip(d, W): m = vpm(d); return W[:, 0:1] * m[0] + W[:, 1:2] * m[1] + W[:, 2:3] * m[2] + m[3]
