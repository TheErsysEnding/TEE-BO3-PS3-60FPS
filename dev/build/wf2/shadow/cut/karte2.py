"""karte2.py [copies, default 8]   (needs the console: only for the leading session)   |   karte2.py again   (only the evaluation of the copies that are on the PC)   |   karte2.py test   (offline test of the evaluation)
In a picture that stands still (freeze.py 0, or freeze.py 0 fire, before): copies the 12 MB of the shadow maps with the switch of the short index lists 0, 1, 0, 1 ... and compares every depth value, like karte.py. New: every copy also holds
the drawing commands of that picture. When two copies differ, it says WHY: which draws have another placement in the two pictures (things that moved: the game's own doing), and whether every value that differs lies on such a thing.
A value that differs and lies on nothing that moved would be a mistake of the short lists. Works with the part inside of the build or loaded by partlive; both addresses are read out of the running game and checked before anything is written."""
import os, sys, re, time, glob, json, struct, collections; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/shadow']
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numpy as np
D = os.environ.get('KARTE', '@BO3@/logs/snap/karte/'); NAMES = json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']; MAPS, NM = 0xc17b0000, 0xc00000; PARTS = [(MAPS, NM), (0x30000000, 0x60000), (0x380d0000, 0x7b0000)]
MESH = {}                                                       # memory of the things that moved: address -> bytes
class Copy:
    """one dump file of the plugin: 16 words of header, then pieces {address, length, contents}"""
    def __init__(s, f):
        s.f = f; d = np.memmap(f, np.uint8, 'r'); s.h = struct.unpack('>16I', bytes(d[:64])); s.R = []; o = 64
        while o + 8 <= len(d): a, n = struct.unpack('>2I', bytes(d[o:o + 8])); s.R.append((a, d[o + 8:o + 8 + n])); o += 8 + n
        s.maps = [r[1] for r in s.R if r[0] == MAPS][0].view('>u4')
    def rd(s, a, n):
        for b, d in s.R:
            if b <= a and a + n <= b + len(d): return bytes(d[a - b:a - b + n])
        return None
    def u(s, a): x = s.rd(a, 4); return None if x is None else struct.unpack('>I', x)[0]
    def depth(s, i): z = s.maps[i * 0x40000:(i + 1) * 0x40000].reshape(512, 512) if i < 4 else s.maps[(i - 3) * 0x100000:(i - 2) * 0x100000].reshape(1024, 1024); return (np.asarray(z).astype(np.int64)) >> 8       # 0..3 the lamps, 4 near, 5 far sun map
NAME = ['lamp 1', 'lamp 2', 'lamp 3', 'lamp 4', 'near sun map', 'far sun map']
def walk(m, a):
    ret = []; n = 0
    while n < 3000000:
        n += 1; w = m.u(a)
        if w is None:
            if ret: a = ret.pop(); continue                     # a list that is not in the copy (vertex programs): go back
            return
        if w & 0xe0000003 == 0x20000000:
            t = 0x30000000 + (w & 0x1ffffffc)
            if t == a: return
            a = t; continue
        if w & 3 == 1: a = 0x30000000 + (w & 0xfffffffc); continue
        if w & 3 == 2: ret.append(a + 4); a = 0x30000000 + (w & 0x1ffffffc); yield 0x20001, (a,); continue
        if w == 0x20000:
            if not ret: return
            a = ret.pop(); continue
        c = w >> 18 & 0x7ff
        if c:
            x = m.rd(a + 4, 4 * c)
            if x is None: return
            yield w & 0xfffc | (0x10000 if w & 0x40000000 else 0), struct.unpack('>%dI' % c, x)
        a += 4 + 4 * c
def draws(m):
    """the draws of the steps 8 and 9: [map, corner address, index address, number, placement (rows 376..379, 392), matrix (372..375), viewport, program, culling, sum over the bones (0 = no figure)]"""
    base, slot, ng = m.h[14], m.h[15], len(NAMES); want = struct.pack('>II', 0x00041800, 0x01000000 | (base + slot * 2 * ng + 2) << 4); S = []
    for b, d in m.R:
        if b == MAPS: continue
        q = bytes(d); k = q.find(want)
        while k >= 0: S.append(b + k); k = q.find(want, k + 1)
    best = []
    for st in S:
        G = {}; C = np.zeros(2048, np.uint32); step = []; O = []; T = []; vp = call = 0; ld = 0; zeta = None; mp = -1
        for me, V in walk(m, st):
            if me == 0x20001: call = V[0]; vp = call; continue
            ni = me >> 16; me &= 0xffff
            if me == 0x1800:
                k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
                if 0 <= k < 2 * ng:
                    if k & 1:
                        if step and step[-1] == k >> 1: step.pop()
                        if k >> 1 == 9: break
                    else: step.append(k >> 1)
                    continue
            if me == 0x1efc: C[4 * V[0]:4 * V[0] + len(V) - 1] = V[1:]; continue
            for i, v in enumerate(V):
                r = me if ni else me + 4 * i
                if r == 0x1824: T.append((v & 0xffffff, (v >> 24) + 1))
                elif r == 0x1808:
                    if v: T = []; prim = v
                    elif T and step and step[-1] in (8, 9) and prim == 5:
                        k = (G.get(0x214, 0) - 0x17b0000) >> 20 if step[-1] == 9 else 4 + ((G.get(0x2b8, 0) >> 16) >= 1024)          # the far sun map lies 1024 rows below the near one: window offset
                        O.append((k, G.get(0x1680, 0), (G.get(0x181c, 0) & 0x7fffffff) + 2 * T[0][0], sum(t[1] for t in T), C[4 * 376:4 * 380].tobytes() + C[4 * 392:4 * 393].tobytes(), C[4 * 372:4 * 376].copy(), tuple(G.get(x, 0) for x in (0xa20, 0xa24, 0xa30, 0xa34)), vp, bool(G.get(0x183c, 0)), hash(C[:4 * 372].tobytes()) if (G.get(0x1740 + 56, 2) >> 4 & 15) > 0 else 0))
                    T = []
                else: G[r] = v
        if len(O) > len(best): best = O
    return best
F = lambda x: np.frombuffer(np.asarray(x, np.uint32).astype('>u4').tobytes(), '>f4').astype(np.float64)
def moved(a, b):
    """things that are drawn in both pictures (same corners, same map) but with another placement: ({map: [draw]}, number of draws that are only left out)"""
    R = collections.defaultdict(list); left = 0; ka, kb = [collections.defaultdict(list) for _ in 'ab']
    for K, O in ((ka, a), (kb, b)):
        for d in O: K[d[0], d[1], d[7]].append(d)
    for k in set(ka) | set(kb):
        x, y = {(d[4], d[9]) for d in ka[k]}, {(d[4], d[9]) for d in kb[k]}; ox, oy = x - y, y - x
        if ox and oy: R[k[0]] += [d for d in ka[k] + kb[k] if (d[4], d[9]) in ox | oy]            # a new placement and an old one that is gone
        elif ox or oy: left += 1
    return R, left
def cover(D_, get, size):
    """texels on which the draws lie (all triangles of their longest known list), one texel of margin"""
    import ras; Z = np.zeros((size, size)); I = np.full((size, size), -1, np.int32); t = np.zeros((size, size), np.int32); cnt = np.zeros(8, np.int64); miss = 0
    for d in D_:
        ib = get(0x30000000 + d[2], 2 * d[3])
        if ib is None: miss += 1; continue
        ix = np.frombuffer(ib, '>u2').astype(np.int64); lo, hi = int(ix.min()), int(ix.max()); pb = get(0x30000000 + (d[1] & 0x7fffffff) + 8 * lo, 8 * (hi - lo + 1))
        if pb is None: miss += 1; continue
        p = np.frombuffer(pb, '>i2').reshape(-1, 4)[:, :3].astype(np.float64); P = F(np.frombuffer(d[4], np.uint32)).reshape(5, 4); M_ = F(d[5]).reshape(4, 4); vx, vy, sx, sy = F(np.array(d[6], np.uint32))
        q = p * P[4, 3] + P[4, :3]; w = q[:, :1] * P[0, :3] + q[:, 1:2] * P[1, :3] + q[:, 2:] * P[2, :3] + P[3, :3]; h = w[:, :1] * M_[0] + w[:, 1:2] * M_[1] + w[:, 2:] * M_[2] + M_[3]; W = h[:, 3]
        T = (ix - lo).reshape(-1, 3); T = T[(W[T] > 1e-3).all(1)]; W = np.where(W > 1e-3, W, 1e-3); ox, oy = (vx - abs(sx), vy - abs(sy))
        ras.tris(h[:, 0] / W * sx + vx - ox, h[:, 1] / W * sy + vy - oy, np.full(len(W), .5), T, Z, I, 1, size, size, 0, 0., 0., cnt, t, 0, -9., 9.); Z[:] = 0
    k = I >= 0; g = k.copy(); g[1:] |= k[:-1]; g[:-1] |= k[1:]; k = g.copy(); g[:, 1:] |= k[:, :-1]; g[:, :-1] |= k[:, 1:]; return g, miss
def evaluate(C, sw, fetch=None):
    """C = copies, sw = switch of each; compares everything with the first copy with switch 0 and with the neighbour before it"""
    print('reading the commands of %d copies ...' % len(C)); W = [draws(c) for c in C]; print('draws in the shadow maps per copy:', [len(w) for w in W]); bad = 0; pairs = [(0, i) for i in range(1, len(C))] + [(i, i + 1) for i in range(1, len(C) - 1)]; need = {}; J = []
    for i, j in pairs:
        n = [int((C[i].depth(k) != C[j].depth(k)).sum()) for k in range(6)]; R, left = moved(W[i], W[j]); J.append((i, j, n, R, left))
        for k in R:
            for d in R[k]: need[d[2], d[3], d[1]] = 1
    if len(need) > 60: print('*** %d different meshes have another placement: the picture does not stand still, please freeze it again ***' % len(need)); return 1
    if fetch and need: fetch(sorted(need))
    get = lambda a, n: next((v[a - b:a - b + n] for b, v in MESH.items() if b <= a and a + n <= b + len(v)), None)
    for i, j, n, R, left in J:
        t = '%s(%d) against %s(%d): ' % ('new' if sw[i] else 'old', i, 'new' if sw[j] else 'old', j)
        if not sum(n) and not R: print(t + '0 of 3145728 depth values differ, nothing moved'); continue
        print(t + '%d of 3145728 depth values differ' % sum(n), {NAME[k]: v for k, v in enumerate(n) if v}); un = 0
        for k in range(6):
            if not n[k] and k not in R: continue
            fig = len({d[9] for d in R.get(k, []) if d[9]}) // 2; L = [d for d in R.get(k, []) if not d[9]]; size = 512 if k < 4 else 1024; di = C[i].depth(k) - C[j].depth(k); g, miss = cover(L, get, size) if L else (np.zeros((size, size), bool), 0); o = int(((di != 0) & ~g).sum()); un += o; s = np.abs(di[di != 0])
            print('     %-13s %5d differ (by 1 step of 2^24: %d, largest %d); things with another placement: %d, meshes %s%s; values that differ and lie on NONE of them: %d%s' % (NAME[k], n[k], int((s == 1).sum()), int(s.max()) if len(s) else 0, len({d[4] for d in L}) // 2, sorted({'%x' % (d[1] & 0x7fffffff) for d in L})[:6], ', moved by at most %.6f units' % shift(L) if L else '', o, (' (%d meshes could not be read)' % miss if miss else '') + (' (BUT %d figures have other bones, their place is not worked out here)' % fig if fig else '')))
        print('     -> ' + ('EXPLAINED: every value that differs lies on a thing that the game itself moved between the two pictures' if not un else '*** %d VALUES WITHOUT A REASON ***' % un)); bad += un
    print('RESULT:', 'the short lists change nothing (every difference comes from things that moved)' if not bad else '%d values without a reason: please leave logs/snap/karte as it is and tell shadow' % bad); return bad
def shift(L):
    """largest distance between the old and the nearest new place of the same mesh"""
    r = 0.; G = collections.defaultdict(dict)
    for d in L: G[d[1]][d[4]] = F(np.frombuffer(d[4], np.uint32)).reshape(5, 4)[:4, :3]
    for g in G.values():
        v = list(g.values())
        for x in v: r = max(r, min([float(np.abs(x - y).max()) for y in v if y is not x] or [0.]))
    return r
def places(f, send):
    """addresses of the header and of the switch, read out of the RUNNING game: the call at 40f8cc leads to cut_pool, whose first four instructions name both (the same for a part inside of the build and for one loaded by partlive).
    Nothing may be written before everything here is right: in another build the same address can lie in the middle of a program. Returns None and says why if something does not fit."""
    def rd(a, n):
        t = send(f, 'r32 %x %x' % (a, n), 20, 1.5); m = re.search(r'^%08x: ([0-9a-f ]*)$' % a, t, re.M); w = [int(x, 16) for x in m[1].split()] if m else []; return w if len(w) == n else None
    sx = lambda v: (v & 0xffff ^ 0x8000) - 0x8000; w = rd(0x40f8cc, 1)
    if not w or w[0] >> 26 != 18 or w[0] & 3 != 1: print('STOP, nothing written: the part is not in the running game (word at 40f8cc: %s)' % (w and '%08x' % w[0])); return None
    t = 0x40f8cc + ((w[0] & 0x3fffffc) ^ 0x2000000) - 0x2000000; c = rd(t, 4)
    if not c or [x >> 16 for x in (c[0], c[1], c[2], c[3])][1::2] != [0x3929, 0x8063] or c[0] >> 16 != 0x3d20 or c[2] >> 16 != 0x3c60: print('STOP, nothing written: at %x is not the code of cut_pool: %s' % (t, c and ' '.join('%08x' % x for x in c))); return None
    H = (c[0] << 16 & 0xffffffff) + sx(c[1]); S = (c[2] << 16 & 0xffffffff) + sx(c[3])
    if len(A) > 2 and (int(A[1], 16), int(A[2], 16)) != (H, S): print('STOP, nothing written: the running game uses header %x and switch %x, not %s and %s' % (H, S, A[1], A[2])); return None
    h, k = rd(H, 3), rd(S, 1)
    if not h or not k or k[0] > 1 or h[0] > 1 or h[1] not in (0, 0x80000) or h[2] not in (0, 1, 2, 3, 9): print('STOP, nothing written: header %x: %s, switch %x: %s' % (H, h, S, k)); return None
    print('running game: header %x (state %d), switch %x = %d' % (H, h[2], S, k[0])); return H, S
def state(b): w = struct.unpack('>25I', b[:100]); return 'state %d, lists made %d (%d -> %d triangles), short lists used far %d near %d last lamp %d, pool nearly full %d' % (w[2], w[8], w[9], w[10], w[13], w[17], w[21], w[24])
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); mode = A[0] if A else '8'
    if mode == 'test': import karte2t; sys.exit(karte2t.main())
    if mode == 'again':
        sw = json.load(open(D + 'switch.json')); [MESH.__setitem__(int(f.split('mesh_')[1][:8], 16), open(f, 'rb').read()) for f in glob.glob(D + 'mesh_*')]; sys.exit(1 if evaluate([Copy(D + 'copy%d.bin' % i) for i in range(len(sw))], sw) else 0)
    from remote import send; from ps3 import ftp, get as load, T; f = ftp(); q = places(f, send)
    if not q: f.quit(); sys.exit(2)
    H, S = q; SET = ('code %x %d' if S < 0x2000000 else 'w32 %x %d'); sw = [i & 1 for i in range(int(mode))]
    def fetch(L):
        """indices and corners of the things that moved, out of the running game"""
        def snap(Q):
            O = []
            for i in range(0, len(Q), 9):
                send(f, 'snap ' + ' '.join('%x %x' % (a & ~15, (a & 15) + n + 15 & ~15) for a, n in Q[i:i + 9]), 20, 1.5, 1.5); time.sleep(.5); x = load(f, T + 'tee_dump.bin'); o = 64
                while o + 8 <= len(x): a, n = struct.unpack('>2I', x[o:o + 8]); MESH[a] = x[o + 8:o + 8 + n]; o += 8 + n
        snap([(0x30000000 + i0, 2 * n) for i0, n, p in L]); B = []
        for i0, n, p in L:
            a = 0x30000000 + i0; x = MESH[a & ~15]; ix = np.frombuffer(x[a & 15:(a & 15) + 2 * n], '>u2'); lo, hi = int(ix.min()), int(ix.max()); B.append((0x30000000 + (p & 0x7fffffff) + 8 * lo, 8 * (hi - lo + 1)))
        snap(B)
        for a, x in MESH.items(): open(D + 'mesh_%08x' % a, 'wb').write(x)
    try:
        for g in glob.glob(D + 'mesh_*'): os.remove(g)
        send(f, SET % (S, 1) + '; wait 6000', 30, 1.5, 6)                                      # the lists fill up
        for i, k in enumerate(sw):
            a = send(f, SET % (S, k) + '; wait 700; snap ' + ' '.join('%x %x' % p for p in PARTS + [(H, 0x80)]), 40, 1.5, 1.5); assert 'snap ok' in a, a
            time.sleep(1.5); d = load(f, T + 'tee_dump.bin'); assert len(d) >= 64 + sum(n + 8 for _, n in PARTS), len(d); open(D + 'copy%d.bin' % i, 'wb').write(d); print('copy %d, switch %d:' % (i, k), state(d[-128:])); del d
        json.dump(sw, open(D + 'switch.json', 'w')); send(f, SET % (S, 1), 10, 1.5); r = evaluate([Copy(D + 'copy%d.bin' % i) for i in range(len(sw))], sw, fetch)
    finally: f.quit()
    sys.exit(1 if r else 0)
