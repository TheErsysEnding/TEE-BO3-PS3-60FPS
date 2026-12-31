"""t_lists.py [snap] [n] : lists.c against the old loops at every call in a whole picture with all jobs (simulation), real data and n random variations per call"""
import sys, random, struct, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_main/sim'); from sim import *
A = [x for x in sys.argv[1:]]; snap = A[0] if A else 'fire'; NR = int(A[1]) if len(A) > 1 else 40; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); import tst
B, V = tst.build('@BO3@/build/wf1/r2_main/p2/live_b.json'); S = Sim(snap, T35, order='lazy', skip=[]); m = S.m; rnd = random.Random(11); M32 = 0xffffffff
for a, b in B: m.write(a, b)
SITES = [(a, w) for a, w in V['3'] if a in (0x3e8954, 0x3e8e30)]; ORG = [(a, m.r32(a)) for a, w in SITES]; assert len(SITES) == 2; print('places', [('%x' % a, '%08x' % w) for a, w in SITES], 'old', ['%08x' % w for a, w in ORG])
st = [0]; tot = [0, 0, 0]; T = collections.Counter()
OWN = {a + i for a, w in SITES for i in range(4)}
def mem(m): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if o[i] != b[i] and a + i not in OWN}
def cmp(m, fn, a, tag):
    out = []
    for new in (0, 1):
        for (x, w), (y, o) in zip(SITES, ORG): m.write(x, struct.pack('>I', w if new else o))
        r = m.call(fn, *a, check=False); out.append((r.ok, mem(m), r.n)); m.reset()
        if not r.ok: print('   ', tag, 'new' if new else 'old', r.stop, m.where(r)[:120])
    tot[0] += 1; ok = out[0][0] == out[1][0] and out[0][1] == out[1][1]
    if not ok:
        tot[1] += 1; d = [x for x in set(out[0][1]) | set(out[1][1]) if out[0][1].get(x) != out[1][1].get(x)]
        if tot[1] < 12: print('WRONG', tag, '%x' % fn, a, len(out[0][1]), len(out[1][1]), ['%x' % x for x in sorted(d)[:8]], out[0][0], out[1][0])
    return out[0][2], out[1][2], len(out[0][1])
def walk(m, s, c, mat, model):
    """can the old function read c surfaces from s on and their materials?"""
    for _ in range(c):
        v = struct.unpack('>i', m.read(s, 4))[0]
        if v == -2: s += 4
        elif v > -16:
            if model or v < -16: return 0
            s += 36
        else:
            if v < -16 - 64: return 0
            s += 36 * (-16 - v) + 36
        g = m.r32(mat); mat += 4
        if not g: return 0
        m.r32(m.r32(g + 4) + 8); m.r32(m.r32(g + 24) + 16 * 4)
    return s
def good_fig(m, e):
    try:
        if not m.r32(e + 108): return True
        k = struct.unpack('>h', m.read(0x231e868 + 2 * (struct.unpack('>H', m.read(e + 130, 2))[0] + 1537 * struct.unpack('>b', m.read(m.r32(e + 116) + 4, 1))[0]), 2))[0]; d = 0x22ce060 + 160 * k if k else m.r32(e + 112); n = m.read(d + 154, 1)[0]; a = m.r32(d + 8)
        if not n or n > 16: return n == 0
        s = m.r32(e + 108)
        for i in range(n):
            l = struct.unpack('>b', m.read(e + 76 + i, 1))[0]
            if l == -1: continue
            if l < 0 or l > 3: return False
            x = m.r32(a + 4 * i); q = m.r32(x + 56 + 4 * l)
            c = m.read(q + 32, 1)[0]
            if not q or c > 64 or not m.r32(x + 72): return False
            s = walk(m, s, c, m.r32(m.r32(x + 72) + 12 * l + 4), 0)
            if not s: return False
        return True
    except Exception: return False
def good_mod(m, e):
    try:
        x = m.r32(e + 4); l = m.read(e + 1, 1)[0]; h = struct.unpack('>H', m.read(e + 2, 2))[0]
        if not x or not h or l > 3: return False
        q = m.r32(x + 56 + 4 * l); c = m.read(q + 32, 1)[0] if q else 99; return bool(q) and c <= 64 and bool(m.r32(x + 72)) and bool(walk(m, m.r32(0xe0be58) + 4 * h, c, m.r32(m.r32(x + 72) + 12 * l + 4), 1))
    except Exception: return False
GOOD = {}
def variant(m, fn, a, v, tab):
    """random changes: what is seen, kinds, light, limits, model steps, surface heads"""
    W = []; w = lambda x, b: W.append((x, m.read(x, len(b)), b)); nd, nm = m.r32(0x1bcfa14), m.r32(0x1bf461c); k = rnd.random(); p = rnd.choice((.02, .1, .3, .9)); 
    if not GOOD:
        GOOD['f'] = [good_fig(m, 0x1bcfa18 + 140 * i) for i in range(nd)]; GOOD['m'] = [good_mod(m, 0x1bf4620 + 92 * i) for i in range(nm)]; print('      usable: %d of %d figures, %d of %d models' % (sum(GOOD['f']), nd, sum(GOOD['m']), nm))
    by = lambda g: bytes(rnd.getrandbits(8) & 0xfe | (ok and rnd.random() < p) for ok in g)
    w(0x1bf2a18 + v * 1024, by(GOOD['f'])); w(0x1c0b620 + v * 1024, by(GOOD['m']))
    if rnd.random() < .5: w(0x1bcfa14, struct.pack('>I', rnd.randrange(0, nd + 1))); w(0x1bf461c, struct.pack('>I', rnd.randrange(0, nm + 1)))
    if rnd.random() < .5: w(0x1bc9b04 + tab, struct.pack('>I', rnd.choice((0, 1, 5, 30, 100, 400))))
    ty = 1 if fn == 0x3e8880 else a[2]
    for i in range(nd):
        e = 0x1bcfa18 + 140 * i
        if rnd.random() < .4: w(e + 134, bytes([rnd.choice((255, 1, 6, 8, 11, 15, ty, ty, 0))]))
        if rnd.random() < .3: w(e + 136, bytes([rnd.getrandbits(8)]))
        if rnd.random() < .3: w(e + 128, struct.pack('>H', rnd.randrange(0, 60)))
        if rnd.random() < .05: w(e + 108, bytes(4))
        if rnd.random() < .1: w(e + 76 + rnd.randrange(6), b'\xff')
        s = m.r32(e + 108)
        if s and rnd.random() < .1 and GOOD['f'][i]: w(s, struct.pack('>i', rnd.choice((-1, -7, -15))) if struct.unpack('>i', m.read(s, 4))[0] > -16 else m.read(s, 4))
    for i in range(nm):
        e = 0x1bf4620 + 92 * i
        if rnd.random() < .4: w(e + 85, bytes([rnd.choice((255, 1, 6, 8, 11, 15, ty, ty, 0))]))
        if rnd.random() < .05:
            q = struct.unpack('>H', m.read(e + 2, 2))[0]
            pass
    return W
def h(fn):
    def f(m):
        if st[0]: return 'original'
        st[0] = 1; k = m.regs.copy(); a = [m.regs.r[i] & M32 for i in (3, 4, 5)]
        if fn == 0x3e8880: v = a[0] + 1; tab = 4 * (a[0] + 33); a = a[:1]
        else: v = a[1] + 3; tab = 4 * (3 * a[1] + 41)
        m.keep(); o, n, c = cmp(m, fn, a, 'real'); print('%x %s real: %d -> %d instructions, %d bytes written, wrong so far %d' % (fn, a, o, n, c, tot[1])); q = 0
        for i in range(NR):
            W = variant(m, fn, a, v, tab)
            for x, old, new in W: m.write(x, new)
            m.keep()
            q += cmp(m, fn, a, 'random %d' % i)[2]
            for x, old, new in reversed(W): m.write(x, old)
            m.keep()
        print('      %d variations, %d bytes written on average, wrong so far %d' % (NR, q // max(NR, 1), tot[1])); st[0] = 0; m.regs = k; return 'original'
    return f
for (x, w), (y, o) in zip(SITES, ORG): m.write(x, struct.pack('>I', o))
m.hook(0x3e8880, py=h(0x3e8880), args=0, log=False); m.hook(0x3e8d48, py=h(0x3e8d48), args=0, log=False); r = S.picture(); print(snap, r.n, m.where(r)[:120]); print('ALL', tot[0], 'compared,', tot[1], 'wrong')
