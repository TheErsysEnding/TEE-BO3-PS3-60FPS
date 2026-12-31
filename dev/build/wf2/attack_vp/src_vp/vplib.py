"""Common parts of the vertex program work: memory pictures, command walk with state, program blocks.
Offline only, nothing here talks to the console."""
import sys, struct, mmap, json, collections
sys.stdout.reconfigure(encoding='utf8', errors='replace')
ROOT = '@BO3@/'
sys.path.insert(0, ROOT + 'src')
NAMES = [n for a, n in json.load(open(ROOT + 'src/bo3zm107g.json'))['gpu']]
class Mem:
    """memory ranges out of files, opened with mmap; .rng = [(start, length, mmap, offset)]"""
    def __init__(s): s.rng = []; s.h = None; s.base = 0x30000000; s.F = {}
    def _map(s, p):
        if p not in s.F: f = open(p, 'rb'); s.F[p] = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        return s.F[p]
    def cmd(s, name):
        """recording of cmdscan/framedump: name in logs/zm6 or a full path"""
        p = name if '/' in name else ROOT + 'logs/zm6/%s.cmd' % name; m = s._map(p); s.h = struct.unpack_from('>16I', m); s.base = s.h[4]; o = 64
        while o + 8 <= len(m):
            a, n = struct.unpack_from('>2I', m, o); s.rng.append((a, min(n, len(m) - o - 8), m, o + 8)); o += 8 + n
        return s
    def snap(s, name):
        d = ROOT + 'logs/snap/%s/' % name; J = json.load(open(d + 'snap.json'))
        for a, n, f, o in J['regions']: s.rng.append((int(a, 16), n, s._map(d + f), o))
        return s
    def heap(s):
        import glob
        for p in sorted(glob.glob(ROOT + 'build/heap/*.bin')): m = s._map(p); s.rng.append((int(p.replace('\\', '/').split('/')[-1][:-4], 16), len(m), m, 0))
        return s
    def at(s, a, n=4):
        for b, l, m, o in s.rng:
            if b <= a and a + n <= b + l: return m, o + a - b
        return None
    def u(s, a):
        r = s.at(a); return None if r is None else struct.unpack_from('>I', *r)[0]
    def us(s, a, n):
        r = s.at(a, 4 * n); return None if r is None else struct.unpack_from('>%dI' % n, *r)
    def b(s, a, n):
        r = s.at(a, n); return None if r is None else r[0][r[1]:r[1] + n]
def parse_block(rd, a, maxn=4000):
    """vertex program list at address a: (words of the program as 4-tuples, constants {index: value}, other methods [(method, value)], number of words) or None"""
    W = []; C = {}; O = []; i = 0; pend = None
    while i < maxn:
        w = rd(a + 4 * i)
        if w is None: return None
        if w == 0x20000: return [tuple(W[k:k + 4]) for k in range(0, len(W) // 4 * 4, 4)], C, O, i + 1
        if w & 3 or w >> 29 & 3 == 1: return None
        c = w >> 18 & 0x7ff; me = w & 0xfffc; ni = w >> 30 & 1; V = [rd(a + 4 * (i + 1 + k)) for k in range(c)]; i += 1 + c
        if None in V: return None
        for k, v in enumerate(V):
            x = me if ni else me + 4 * k
            if 0xb80 <= x < 0xc00: W.append(v)
            elif x == 0x1efc: pend = v
            elif 0x1f00 <= x < 0x2000 and pend is not None and x < 0x1f80 + 0x80 and x not in (0x1fd8, 0x1ff0, 0x1ff4, 0x1fc0, 0x1ff8): C[pend * 4 + ((x - 0x1f00) >> 2)] = v
            else: O.append((x, v))
    return None
class Draw: __slots__ = ('step', 'n', 'prim', 'vp', 'batches', 'idxaddr', 'idxfmt', 'fmt', 'off', 'inmask', 'outmask', 'bits', 'fp', 'const', 'base', 'baseidx', 'kind', 'addr', 'texc', 'zfunc', 'cull', 'G', 'timeout', 'vstart', 'cver')
def frame(m, consts=False, allstate=False):
    """walks the last complete picture of a recording: yields Draw objects in order (with the state at the draw)
    consts: d.const = {index: 4 raw words} (copied only when changed, d.cver counts the versions)"""
    import cmdscan
    class M: pass
    H = []; h = m.h; ng = len(NAMES); want = 0x01000000 | (h[14] + h[15] * 2 * ng + 2) << 4; key = struct.pack('>II', 0x00041800, want)
    for b, n, f, o in m.rng:
        if not 0x30000000 <= b < 0x40000000: continue
        lim = min(n, 0x9000000); k = f.find(key, o, o + lim)
        while k >= 0: H.append(b + k - o); k = f.find(key, k + 1, o + lim)
    best = None
    for s in H:
        n = sum(1 for _ in _walk(m, s, count=True)); best = max(best or (0, 0), (n, s))
    yield from _draws(m, best[1], consts, allstate)
def _walk(m, start, maxn=3000000, count=False):
    a = start; ret = []; n = 0; base = m.base; h = m.h; ng = len(NAMES); k0 = h[14] + h[15] * 2 * ng; u = m.u; ended = False
    while n < maxn:
        n += 1; w = u(a)
        if w is None: return
        if w & 0xe0000003 == 0x20000000:
            t = base + (w & 0x1ffffffc)
            if t == a: return
            a = t; continue
        if w & 3 == 1: a = base + (w & 0xfffffffc); continue
        if w & 3 == 2:
            t = base + (w & 0x1ffffffc)
            if u(t) is None or t >= 0x39300000: yield a, 'EXT', t; a += 4; continue
            yield a, 'CALL', t; ret.append(a + 4); a = t; continue
        if w == 0x20000:
            if not ret: return
            a = ret.pop(); yield a, 'RET', 0; continue
        c = w >> 18 & 0x7ff; me = w & 0xfffc
        if not c: a += 4; continue
        V = m.us(a + 4, c)
        if V is None: V = tuple((u(a + 4 + 4 * i) or 0) for i in range(c))
        yield a, me | (0x10000 if w & 0x40000000 else 0), V; a += 4 + 4 * c
        if me == 0x1800 and (V[0] >> 4 & 0xfffff) - k0 == 3: return
def _draws(m, start, consts, allstate):
    h = m.h; ng = len(NAMES); k0 = h[14] + h[15] * 2 * ng; st = []; G = {}; C = {}; cv = 0; Cs = {}; cur = None; vp = None; pend = 0; dirty = True; ext = None
    for a, me, V in _walk(m, start):
        if me == 'EXT': vp = V; ext = V; continue
        if me == 'CALL':
            w = m.u(V)
            if w == 0x81e9c: vp = V
            continue
        if me == 'RET': continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - k0
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                else: st.append(k >> 1)
            continue
        if me == 0x1efc and not ni:
            pend = V[0]
            for i in range(1, len(V)): C[pend * 4 + i - 1] = V[i]
            pend += (len(V) - 1) >> 2; cv += 1; dirty = True; G['nc'] = G.get('nc', 0) + len(V) - 1; continue
        if 0x1f00 <= me < 0x1f80 and not ni:
            for i, v in enumerate(V): C[pend * 4 + ((me - 0x1f00) >> 2) + i] = v
            cv += 1; dirty = True; continue
        if me == 0x1e9c and a < 0x38000000 and vp is None: vp = a
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i
            if x == 0x1808:
                if v: cur = Draw(); cur.prim = v; cur.batches = []; cur.addr = a; cur.kind = None
                elif cur is not None:
                    d = cur; d.step = st[-1] if st else -1; d.n = sum(c for f, c in d.batches); d.vp = vp; d.idxaddr = G.get(0x181c, 0); d.idxfmt = G.get(0x1820, 0)
                    d.fmt = [G.get(0x1740 + 4 * j, 0) for j in range(16)]; d.off = [G.get(0x1680 + 4 * j, 0) for j in range(16)]; d.inmask = G.get(0x1ff0); d.outmask = G.get(0x1ff4); d.bits = G.get(0x1ff8, 0); d.fp = G.get(0x8e4, 0); d.base = G.get(0x1738, 0); d.baseidx = G.get(0x173c, 0); d.texc = 0; d.zfunc = G.get(0xa6c); d.cull = (G.get(0x183c), G.get(0x1830), G.get(0x1834)); d.timeout = G.get(0x1fc0); d.vstart = G.get(0x1ea0); d.cver = cv
                    d.G = dict(G) if allstate else None
                    if consts:
                        if dirty: Cs = dict(C); dirty = False
                        d.const = Cs
                    else: d.const = G.get('nc', 0)
                    G['nc'] = 0; yield d; cur = None
            elif x in (0x1824, 0x1814) and cur is not None: cur.batches.append((v & 0xffffff, (v >> 24) + 1)); cur.kind = 'idx' if x == 0x1824 else 'arr'
            else: G[x] = v
