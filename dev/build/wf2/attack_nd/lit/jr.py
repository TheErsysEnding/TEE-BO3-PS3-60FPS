"""jr.py: runs the game's whole drawing job r_draw_lit (translated SPE code, simulator of the models agent, own copy) on the memory of the snapshot 'fire' for one list; list 19 = EMISSIVE_FX, 14 = TRANS.
jr.py build name image [file@ls ..]  translates a program;  run(prog, img, ...) -> result; follow() = the finished commands"""
import sys, os, struct, json, collections, numpy as np; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
H = '@BO3@/build/wf2/attack_nd/lit/'; sys.path[:0] = [H]; import msim, mkjob; from msim import P32
EXE = 0xb81e80; IMG = '@BO3@/build/spe/r_draw_lit.bin'; FIN = 0x1c2e0; RCD = 0xe0cd60
class Mem:
    def __init__(s, name='fire'):
        s.d = '@BO3@/logs/snap/%s/' % name; s.R = [(int(a, 16), l, o) for a, l, x, o in json.load(open(s.d + 'snap.json'))['regions']]; s.f = np.memmap(s.d + 'mem.bin', np.uint8, 'r'); s.name = name
    def arr(s, a, n, t='>u4'):
        n *= np.dtype(t).itemsize
        for b, l, o in s.R:
            if b <= a and a + n <= b + l: return np.frombuffer(s.f[o + a - b:o + a - b + n].tobytes(), t)
        raise KeyError(hex(a))
    def u(s, a): return int(s.arr(a, 1)[0])
    def regions(s): return [(s.d + 'mem.bin', a, l, o) for a, l, o in s.R]
def stopimg(d): d = bytearray(d); d[FIN:FIN + 4] = P32(0x307fff80); return bytes(d)          # 'list finished' (talks to the job manager) -> end of the run
def build(name, img, more=()):
    p = H + name + '.img'; open(p, 'wb').write(stopimg(img)); return mkjob.make(name, [p + '@4000'] + list(more))
def run(m, prog, img, kind=19, fd=None, put=(), keys=None, prof=None, dump=0x60000, log=False, extra=()):
    """put = [(ea, bytes)] changed memory before the start; keys = other list of keys; extra = [(ea, n)] memory read after the run"""
    fd = fd or m.u(0xe0be58); view = m.u(fd + 0xda2cc); Q = [0] * 32; Q[7] = RCD; Q[9:12] = [0x2552200, 0xe13740, 0xe137c0]; Q[12] = fd; Q[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); Q[14] = view; Q[15] = m.u(view + 1904) + 48 * kind; Q[16] = 1 << 16 | (kind & 255) << 8 | kind & 255; Q[30] = EXE; Q[31] = len(img)
    pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); s = msim.Script(); s.L(0x4000, stopimg(img)); s.M(EXE, bytes(img)); s.L(0x3f80, P32(*Q)); s.L(0x3e00, P32(0, 0, 0, 0)); s.R(0, 0x3fffc); s.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); s.R(3, *[0x3f80] * 4)
    z = Q[13] + 128 + 48 * kind; hd = m.u(z + 20); s.M(z, P32(hd, hd + 0x3ff0, hd + 0x80))
    if keys is not None: a = m.u(Q[15]); s.M(a, b''.join(struct.pack('>Q', k) for k in keys)); s.M(Q[15] + 4, P32(len(keys)))
    for a, b in put: s.M(a, b)
    s.X(0x4000, None, 60); s.D(pool, used + dump, 'pool'); s.D(fd + 0xda260, 16, 'cnt'); s.d(0, 0x40000, 'ls')
    for q in range(128): s.r(q, ('r', q))
    for a, n in extra: s.D(a, n, a)
    O, txt, rc = msim.run(prog, m.regions() + [('-', 0x03f00000, 0x1000, 0)], s, 'r_' + prog, dict(SECS=100, **(dict(PROF=prof) if prof else {}), **(dict(LOG=1) if log else {})))
    if rc or len(O) < 4: raise SystemExit('failed: ' + txt[-3000:])
    class X: pass
    x = X(); x.cyc, x.ninst, x.dma = O[0][2][2], O[0][2][3], O[0][2][6]; x.info = O[0][2]; x.base = pool; x.mem = np.frombuffer(O[1][2], '>u4'); x.used = struct.unpack('>4I', O[2][2])[2] - used; x.ls = O[3][2]; x.head = hd; x.fresh = m.u(fd + 0xda268); x.regs = [struct.unpack('>4I', d) for _, k, d in O[4:132]]; x.extra = {k: d for _, k, d in O[132:]}; x.txt = txt; return x
def multi(prog, img, cases, m, kind=19, dump=0x20000, secs=300, ls=False, puts=False):
    """many runs in one process: cases = [dict(fd, put, keys)], every one starts from the memory of the snapshot"""
    S = msim.Script(); I = []; im = stopimg(img); st = m.u(0xe0be58)
    for c in cases:
        fd = c.get('fd', 0x1997400); k = c.get('kind', kind); view = m.u(fd + 0xda2cc); Q = [0] * 32; Q[7] = RCD; Q[9:12] = [0x2552200, 0xe13740, 0xe137c0]; Q[12] = fd; Q[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); Q[14] = view; Q[15] = m.u(view + 1904) + 48 * k; Q[16] = 1 << 16 | (k & 255) << 8 | k & 255; Q[30] = EXE; Q[31] = len(img)
        pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); S.Z(); S.L(0x4000, im) if not c.get('noload') else S.L(0x33600, np.random.default_rng(len(I)).bytes(0x9000)); S.M(EXE, bytes(img)); S.L(0x3f80, P32(*Q)); S.L(0x3e00, P32(0, 0, 0, 0)); S.R(0, 0x3fffc); S.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); S.R(3, *[0x3f80] * 4)
        z = Q[13] + 128 + 48 * k; hd = m.u(z + 20); S.M(z, P32(hd, hd + 0x3ff0, hd + 0x80))
        if c.get('keys') is not None: a = m.u(Q[15]); S.M(a, b''.join(struct.pack('>Q', q) for q in c['keys'])); S.M(Q[15] + 4, P32(len(c['keys'])))
        for a, b in c.get('put', ()): S.M(a, b)
        S.X(0x4000, None, 60); S.D(hd, 0x4000, 'head'); S.D(pool + used, dump, 'pool'); S.D(fd + 0xda260, 16, 'cnt'); I.append((pool, used, hd))
        if ls: S.d(0, 0x40000, 'ls')
    O, txt, rc = msim.run(prog, m.regions() + [('-', 0x03f00000, 0x1000, 0)], S, 'm_' + prog, dict(SECS=secs, **(dict(PUTS='puts_%s.bin' % prog) if puts else {}))); n = 5 if ls else 4
    if rc or len(O) != n * len(cases): raise SystemExit('failed: rc %s, %d of %d answers\n%s' % (rc, len(O), n * len(cases), txt[:600] + ' ... ' + txt[-2400:]))
    class X: pass
    R = []
    for i, (pool, used, hd) in enumerate(I):
        o = O[n * i:n * i + n]; x = X(); x.info = o[0][2]; x.cyc, x.ninst, x.dma = x.info[2], x.info[3], x.info[6]; x.segs = [(hd, np.frombuffer(o[1][2], '>u4')), (pool + used, np.frombuffer(o[2][2], '>u4'))]; x.used = struct.unpack('>4I', o[3][2])[2] - used; x.head = hd; x.ls = o[4][2] if ls else None; assert x.used <= dump, 'dump too small'; R.append(x)
    if puts:
        b = open(H + 'spu/puts_%s.bin' % prog, 'rb').read(); o = 0; k = -1
        for x in R: x.puts = []
        while o < len(b):
            a, n = struct.unpack_from('>2I', b, o); o += 8
            if a == 0: k = n; continue
            R[k].puts.append((a, b[o:o + n])); o += n
    return R
def follow2(x, jumps=False):
    """like follow, for results of multi()"""
    O = []; a = x.head + 0x80; (b0, m0), (b1, m1) = x.segs
    def at(a):
        if b1 <= a < b1 + 4 * len(m1): return int(m1[(a - b1) // 4])
        assert b0 <= a < b0 + 4 * len(m0), hex(a); return int(m0[(a - b0) // 4])
    while 1:
        w = at(a)
        if w == 0: a += 4; continue
        if w >> 29 == 1 and w & 3 == 0:
            t = 0x30000000 + (w & 0x1ffffffc)
            if t == a: O.append((a, 'wait', ())); a += 4; continue
            if jumps: O.append((a, 'jump', (t,)))
            if not b1 <= t < b1 + 4 * len(m1): return O
            a = t; continue
        if w & 3 == 2: O.append((a, 'call', (0x30000000 + (w & 0x1ffffffc),))); a += 4; continue
        if w == 0x20000: O.append((a, 'return', ())); return O
        assert w & 0xa0030003 == 0, (hex(a), hex(w)); n = w >> 18 & 0x7ff; O.append((a, w, tuple(at(a + 4 + 4 * i) for i in range(n)))); a += 4 + 4 * n
def follow(x):
    """commands from head + 128 on, jumps followed: list of (address, header word, values), zero words left out"""
    O = []; a = x.head + 0x80; base = x.base; mem = x.mem; end = base + 4 * len(mem)
    while 1:
        assert base <= a < end, hex(a); w = int(mem[(a - base) // 4])
        if w == 0: a += 4; continue
        if w >> 29 == 1 and w & 3 == 0:
            t = 0x30000000 + (w & 0x1ffffffc)
            if t == a: O.append((a, 'wait', ())); a += 4; continue
            if not base + x.fresh <= t < end: return O
            a = t; continue
        if w & 3 == 2: O.append((a, 'call', (0x30000000 + (w & 0x1ffffffc),))); a += 4; continue
        if w == 0x20000: O.append((a, 'return', ())); return O
        assert w & 0xa0030003 == 0, (hex(a), hex(w)); n = w >> 18 & 0x7ff; O.append((a, w, tuple(int(v) for v in mem[(a + 4 - base) // 4:(a + 4 - base) // 4 + n]))); a += 4 + 4 * n
F32 = lambda v: struct.unpack('>f', P32(v))[0]
def draws(O):
    """[(registers, constants, index numbers, vertex program)] of all draws; the other commands"""
    C = {}; R = {}; D = []; E = []; ix = None; vp = 0; cur = 0
    for a, w, V in O:
        if w == 'call': vp = V[0]; E.append(('call', V[0])); continue
        if type(w) is str: E.append((w, 0)); continue
        me = w & 0xfffc; ni = w >> 30 & 1
        for k, v in enumerate(V):
            x = me if ni else me + 4 * k
            if x == 0x1efc: cur = v
            elif 0x1f00 <= x < 0x1f80: C = dict(C) if k == 1 or x == 0x1f00 else C; C[cur * 4 + (x - 0x1f00 >> 2)] = v
            elif x == 0x1808:
                if v: ix = []
                else: D.append((dict(R), C, ix, vp, a)); ix = None
            elif x == 0x1824: ix += range(v & 0xffffff, (v & 0xffffff) + (v >> 24) + 1)
            else: R[x] = v
            if x != 0x1824: E.append((x, v))
    return D, E
if __name__ == '__main__':
    if sys.argv[1] == 'build': sys.exit(build(sys.argv[2], open(sys.argv[3], 'rb').read(), sys.argv[4:]))
    m = Mem(); img = open(IMG, 'rb').read()
    for kind in map(int, sys.argv[1:] or [19]):
        for fd in (0x1997400, 0x1a8ac80):
            x = run(m, 'jo', img, kind, fd); O = follow(x); D, E = draws(O); nz = np.frombuffer(x.ls, np.uint8)
            print('list %d fd %x: %.3f ms, %d instructions, %d transfers, %d commands, %d draws, sizes %s' % (kind, fd, x.cyc / 3.192e6, x.ninst, x.dma, len(O), len(D), collections.Counter(len(d[2]) for d in D).most_common(6)))
