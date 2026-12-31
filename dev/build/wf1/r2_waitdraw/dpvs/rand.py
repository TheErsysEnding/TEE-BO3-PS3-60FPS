"""rand.py snap image.bin variants [seed]: r_dpvs_static old against new
 1. rows: all jobs one behind the other on the same SPE WITHOUT loading the program again (like the job kernel does it), three rounds with another picture number and cleared arrays between them, order turned round
 2. variants: other planes, other occluders (moved, larger, more, fewer), cameras somewhere in the map; the result arrays of all jobs must be equal bit by bit"""
import sys, random, math; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
sn, img, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; NEW = 0x41200000; b = open(img, 'rb').read(); m.map(NEW, 0x100000); m.write(NEW, b); J = []
class Done(Exception): pass
def spu(j, prog, size, a):
    if S.name(j) != 'r_dpvs_static': return real(j, prog, size, a)
    J.extend([j] + [k for k in S.jobs if S.name(k) == 'r_dpvs_static']); raise Done
S.spu = spu
try: S.picture()
except Done: pass
S.spudepth = 0; A = JOBAT + 0x80 * 40; U = lambda a, n=1: m.r32(a, n) if n > 1 else m.r32(a)
ROOM = [0x40000, 0]
def go(j, new, ctx, warm):
    if new: m.call(SPUOPT, 7, 0x2e700, 0x3f000)
    m.write(A, j.b); m.call(SPUOPT, 6, warm); S.spudepth = ctx; x = struct.unpack('>32I', j.b); r = real(j, NEW if new else x[0x78 // 4], len(b) if new else x[0x7c // 4], A); S.spudepth = 0
    if new: ROOM[0] = min(ROOM[0], m.call(SPUOPT, 8, 0x2e700, 0x3f000).r3 & 0xffffffff)
    q = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); return r.r3 & 0xffffffff, q
def delta(): return m.changed(stack=True)
def same(x, y):
    d = {}
    for q, c in ((0, x), (1, y)):
        for ad, o, w in c:
            for i in range(len(w)):
                if o[i] != w[i]: d.setdefault(ad + i, [None, None])[q] = w[i]
    return len(d), [(k, v) for k, v in sorted(d.items()) if v[0] != v[1]]
def pair(j, wn=0, wo=0):                                                     # both programs out of the same memory; the memory ends with the result of the old one
    m.keep(); r1, q1 = go(j, 1, 0, wn); c1 = delta(); m.reset(); r0, q0 = go(j, 0, 1, wo); c0 = delta(); n, d = same(c0, c1); return n, d, r0 == r1, q0, q1
G = U(0x2552200 + 604); FR = 0x2552200; print(sn, len(J), 'jobs, block of the culling', '%x' % G, 'occluders', U(G + 0xb940), 'picture', U(FR)); W = U(0x2552200 + 208) if False else None
# the result arrays: found by what the jobs write
m.keep(); base = m.read(S.spustat, 80); arr = {}
for j in J: go(j, 0, 1, 0)
for a, o, w in delta(): arr[a >> 12] = 1
m.reset(); bad = 0; tot = 0
# 1. rows without loading
views = U(0x32ba8300) if False else None
P = m.read(0x26290, 4) if False else None
def arrays():                                                                # (address, bytes) of the bit arrays of the three views, from the block of the world
    x = [t for t in open_log()]; return x
def open_log():
    m.call(SPUOPT, 1); m.keep()
    for j in J: go(j, 0, 1, 0)
    m.call(SPUOPT, 2); m.reset(); L = open(D + 'sim/out/spulog.bin', 'rb').read(); R = [struct.unpack_from('<4I', L, i) for i in range(0, len(L), 16)]; return sorted({(ea, sz) for k, sz, ea, pc in R if k == 1})
AR = arrays(); print('arrays', ['%x+%d' % x for x in AR]); m.keep(); warmjobs = 0
for rnd in range(3):
    if rnd:
        m.w32(FR, U(FR) + 1)
        for a, n in AR: m.write(a, bytes(n))
    for j in (J if rnd != 1 else J[::-1]):
        n, d, ok, q0, q1 = pair(j, 1, 0); warmjobs += 1; tot += n
        if d or not ok: bad += 1; print('ROW round %d job %d: %d bytes different of %d' % (rnd, J.index(j), len(d), n), ['%x %s' % (k, v) for k, v in d[:4]])
print('rows without loading: %d jobs, %d changed bytes, %d jobs different' % (warmjobs, tot, bad))
# 2. variants
F = lambda a, n: list(struct.unpack('>%df' % n, m.read(a, 4 * n))); lo = [1e9] * 3; hi = [-1e9] * 3
for j in J:
    x = struct.unpack('>32I', j.b); c = x[0x38 // 4]
    root = U(c + 28)
    if root:
        f = F(root, 6)
        for k in range(3): lo[k] = min(lo[k], f[k]); hi[k] = max(hi[k], f[3 + k])
print('bounds of the world', [round(v) for v in lo + hi]); sets = {}
def planes(a, L):                                                            # 20 bytes: normal, distance, three side bytes like the game makes them
    o = b''
    for n, w in L: o += struct.pack('>4f', *n, w) + bytes([12 if n[0] > 0 else 0, 16 if n[1] > 0 else 4, 20 if n[2] > 0 else 8, 0])
    m.write(a, o)
def norm(v): l = math.sqrt(sum(x * x for x in v)); return [x / l for x in v]
def camera():
    p = [random.uniform(lo[k], hi[k]) for k in range(3)]; yaw = random.uniform(0, 6.2832); pit = random.uniform(-.9, .9); h = random.uniform(.2, .9); v = random.uniform(.15, .6); f = [math.cos(pit) * math.cos(yaw), math.cos(pit) * math.sin(yaw), -math.sin(pit)]; r = [math.sin(yaw), -math.cos(yaw), 0.]; u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; L = []
    for s, t, q in ((1, h, r), (-1, h, r), (1, v, u), (-1, v, u)): n = norm([f[k] * t + s * q[k] for k in range(3)]); L.append((n, -sum(n[k] * p[k] for k in range(3))))
    L.append((f, -sum(f[k] * p[k] for k in range(3)))); return L, p, f, r, u
print('planes of the first job', ' | '.join('%.3f %.3f %.3f %.1f %s' % (*F(struct.unpack('>I', J[0].b[0x34:0x38])[0] + 20 * i, 4), m.read(struct.unpack('>I', J[0].b[0x34:0x38])[0] + 20 * i + 16, 4).hex()) for i in range(6)))
m.keep(); nb = nv = 0; T = [0, 0]; OC = m.read(G + 0xa4f0, 80 * 64); NO = U(G + 0xb940); PS = {struct.unpack('>I', j.b[0x34:0x38])[0] for j in J}
for v in range(N):
    m.reset(); kind = random.choice('camera camera shift occ occ grow'.split())
    for a, n in AR: m.write(a, bytes(n))
    L, p, f, r, u = camera(); k = random.randint(1, 14)
    if kind == 'camera':
        for a in PS: planes(a, (L * 3)[:14])
        for i in range(0, 0xa080 - 0x37c, 20): pass
    if kind == 'shift':
        for a in PS:
            for i in range(14): m.wf(a + 20 * i + 12, F(a + 20 * i + 12, 1)[0] + random.choice([0, 0, random.gauss(0, 300), random.gauss(0, 3000)]))
    if kind in ('occ', 'grow', 'camera'):                                     # occluders: volumes behind a rectangle seen from p, or the real ones moved
        no = random.choice([0, 1, 3, 4, 5, 8, 17, 25, 33, 60, 64]); o = b''
        for i in range(no):
            if kind == 'grow': q = list(struct.unpack_from('>20f', OC, 80 * random.randrange(max(NO, 1)))); g = random.gauss(0, 200); q[3::4] = [w + random.uniform(-1, 3) * abs(g) for w in q[3::4]]
            else:
                c = [p[k] + f[k] * random.uniform(20, 800) + r[k] * random.uniform(-400, 400) + u[k] * random.uniform(-200, 200) for k in range(3)]; q = []; s = random.choice([30, 200, 1000, 5000]); C = [[c[k] + sx * s * r[k] + sy * s * u[k] for k in range(3)] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for e in range(4):
                    x, y = C[e], C[(e + 1) % 4]; A1 = [x[k] - p[k] for k in range(3)]; B1 = [y[k] - p[k] for k in range(3)]; n = norm([A1[1] * B1[2] - A1[2] * B1[1] or 1e-9, A1[2] * B1[0] - A1[0] * B1[2], A1[0] * B1[1] - A1[1] * B1[0]]); w = sum(n[k] * p[k] for k in range(3))
                    if sum(n[k] * c[k] for k in range(3)) - w > 0: n = [-x for x in n]; w = -w
                    q += n + [w]
                n = [-x for x in f]; q += n + [sum(n[k] * c[k] for k in range(3))]
            o += struct.pack('>20f', *q)
        m.w32(G + 0xb940, no); m.write(G + 0xa4f0, o)
    js = random.sample(J, min(3, len(J)))
    for j in js:
        n, d, ok, q0, q1 = pair(j, random.choice([0, 1]), 0); nv += 1; nb += n; T[0] += q0[0]; T[1] += q1[0]
        if d or not ok: bad += 1; print('VARIANT %d %s job %d: %d bytes different of %d' % (v, kind, J.index(j), len(d), n), ['%x %s' % (k, w) for k, w in d[:4]])
    m.reset(); m.keep()
    if bad > 10: break
print(sn, 'variants: %d job runs, %d changed bytes, different %d, cycles old %.1f new %.1f ms' % (nv, nb, bad, T[0] / 3.2e6, T[1] / 3.2e6), 'lowest touched byte of the stack %x' % ROOM[0]); S.m.close()
