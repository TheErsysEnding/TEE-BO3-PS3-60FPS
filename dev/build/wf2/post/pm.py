"""pm.py: one recorded picture through mmap (frame1, or hf0/hf1 with the memory of r20 behind them).  M(rec).u/arr/rd; full(m) = every draw, clear, wait and time stamp of the whole picture behind the start mark"""
import sys, struct, mmap, json, os, numpy as np
sys.path.insert(0, '@BO3@/src')
L = '@BO3@/logs/'; NAMES = [n for a, n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]
class M:
    def __init__(s, rec='frame1', snap='r20'):
        p = L + 'zm6/%s.cmd' % rec; p = p if os.path.exists(p) else L + 'snap/%s/frame.cmd' % rec
        f = open(p, 'rb'); d = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); s.h = struct.unpack_from('>16I', d, 0); o = 64; s.R = []; s.name = rec
        while o + 8 <= len(d): a, n = struct.unpack_from('>2I', d, o); s.R.append((a, n, d, o + 8)); o += 8 + n
        s.nrec = len(s.R)
        if snap and os.path.exists(L + 'snap/%s/mem.bin' % snap):
            f = open(L + 'snap/%s/mem.bin' % snap, 'rb'); e = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            for r in json.load(open(L + 'snap/%s/snap.json' % snap))['regions']: s.R.append((int(r[0], 16), r[1], e, r[3]))
        s.base = s.h[4]
    def loc(s, a, n=4, own=False):
        for r in s.R[:s.nrec] if own else s.R:
            if r[0] <= a and a + n <= r[0] + r[1]: return r[2], r[3] + a - r[0]
        return None, 0
    def u(s, a):
        d, o = s.loc(a); return None if d is None else struct.unpack_from('>I', d, o)[0]
    def rd(s, a, n):
        d, o = s.loc(a, n); return None if d is None else d[o:o + n]
    def arr(s, a, n, t):
        t = np.dtype(t); d, o = s.loc(a, n * t.itemsize); return None if d is None else np.frombuffer(d, t, n, o)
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
        if w & 3 == 2:
            t = m.base + (w & 0x1ffffffc)
            if m.u(t) is None: a += 4; continue                 # list outside of the recorded memory
            ret.append(a + 4); yield a, 0x20001, (t,); a = t; continue
        if w == 0x20000:
            if not ret: yield a, 'RETURN?', (); return
            a = ret.pop(); continue
        c = w >> 18 & 0x7ff
        if not c: a += 4; continue
        d, o = m.loc(a + 4, 4 * c); yield a, w & 0xfffc | (0x10000 if w & 0x40000000 else 0), struct.unpack_from('>%dI' % c, d, o) if d is not None else (0,) * c; a += 4 + 4 * c
def starts(m):
    base, slot = m.h[14], m.h[15]; want = struct.pack('>II', 0x00041800, 0x01000000 | (base + slot * 2 * len(NAMES) + 2) << 4); H = []
    for b, n, d, o in m.R[:m.nrec]:
        if b < 0x30000000 or b >= 0x3a000000: continue
        k = d.find(want, o, o + n)
        while k >= 0: H.append(b + k - o); k = d.find(want, k + 1, o + n)
    return H
def best(m):
    b = None
    for h in starts(m):
        n = sum(1 for x in walk(m, h))
        if b is None or n > b[0]: b = (n, h)
    return b[1]
def full(m, start=None):
    """(address, steps, kind, registers or value, extra); DRAW: extra = {'n': points, 'inl': inline words, 'C': vertex constants dict}"""
    if start is None: start = best(m)
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; G = {}; pend = 0; inl = []; C = {}; ld = 0; ptr = []
    for a, me, V in walk(m, start):
        if isinstance(me, str): yield a, tuple(st), 'STOP ' + me, None, 0; break
        if me >= 0x20000: continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng; yield a, tuple(st), 'REPORT', V[0], k
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i
            if x == 0x1efc: ld = v * 4; continue
            if 0x1f00 <= x < 0x1f80: C[ld] = v; ld += 1; continue
            G[x] = v
            if x in (0x1814, 0x1824): pend += (v >> 24) + 1; ptr.append((x, v))
            elif x == 0x1818 or x == 0x180c or x == 0x1810: inl.append((x, v))
            elif x == 0x1808:
                if v == 0: yield a, tuple(st), 'DRAW', dict(G), {'n': pend, 'inl': inl, 'C': C, 'ptr': ptr}
                pend = 0; inl = []; ptr = []
            elif x == 0x1d94: yield a, tuple(st), 'CLEAR', dict(G), v
            elif x in (0x110, 0x64, 0x68, 0x6c, 0x1d6c, 0x1d70, 0x1d74, 0x50, 0xe920, 0xe924, 0xe944) or x >= 0x2000: yield a, tuple(st), 'REG %x' % x, v, 0
def tex(G, i):
    o = 0x1a00 + 32 * i
    if not G.get(o + 12, 0) >> 31: return None
    f = G.get(o + 4, 0); s = G.get(o + 24, 0); return '%d:%s%07x %dx%d f%02x' % (i, 'LM?S'[f & 3] if (f & 3) < 3 else '?', G.get(o, 0), s >> 16, s & 0xffff, f >> 8 & 0xff)
def line(a, st, kind, G, x):
    if kind == 'REPORT': return '%8x %s REPORT %x -> %s' % (a, st, G, (NAMES[x >> 1] + (' END' if x & 1 else ' BEGIN')) if 0 <= x < 96 else x)
    if kind in ('DRAW', 'CLEAR'):
        sc = (G.get(0x8c0, 0), G.get(0x8c4, 0)); clip = (G.get(0x200, 0), G.get(0x204, 0)); t = [tex(G, i) for i in range(16)]; t = [y for y in t if y]
        return '%8x %s %s %s Z %x/%x fmt %x p %x F %dx%d A %d,%d %dx%d FP %x ctl %x bl %x %x/%x M %x Z %x/%x at %x st %x | %s' % (a, st, kind, x['n'] if kind == 'DRAW' else x, G.get(0x210, 0), G.get(0x214, 0), G.get(0x208, 0), G.get(0x20c, 0), clip[0] >> 16, clip[1] >> 16, sc[0] & 0xffff, sc[1] & 0xffff, sc[0] >> 16, sc[1] >> 16, G.get(0x8e4, 0), G.get(0x1d60, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x318, 0), G.get(0x324, 0), G.get(0xa74, 0), G.get(0xa70, 0), G.get(0x304, 0), G.get(0x328, 0), '  '.join(t))
    return '%8x %s %s %s' % (a, st, kind, G if G is None else '%x' % G)
if __name__ == '__main__':
    m = M(sys.argv[1]); s = best(m); print('start %x' % s, ['%x' % x for x in m.h], [('%x' % r[0], '%x' % r[1]) for r in m.R[:m.nrec]])
    want = set(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 else None; n = 0
    for e in full(m, s):
        if want and not (e[1] and e[1][-1] in want) and not (99 in want and not e[1]): continue
        if e[2].startswith('REG') and 'r' not in sys.argv[3:]: continue
        print(line(*e)[:420]); n += 1
        if n > 400: break
