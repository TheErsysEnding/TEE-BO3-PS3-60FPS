"""setbench.py [rounds] [scene] [clock]: how fast is the chip with triangles and with pure depth filling, and which SETTING of the game slows it down?
   (setbench.py list = the tests, setbench.py check = everything offline against the recording, setbench.py sim = counts of the simulator)
Works like cmdbench.py: the game stands in the pause menu, the word 1987500 points for a moment to an own command list in free main memory; no code of the game is changed.
The tests draw into the real picture memories of the game (sun shadow map 1bb0000, depth and colour of the scene 1260000 / f80000) with the real registers of the steps 8, 12 and 15:
the list runs at the very beginning of the picture, the game clears all three before it draws into them. So the tile regions, the compression and the coarse depth test are the real ones.
Meshes: 32 x 32 squares = 2048 triangles per draw, size of a square in pixels: v = visible, h = hidden (depth test fails), b = turned away, o = outside of the picture, t = so small that nearly no pixel is hit."""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
import cmdbench as B
from cmdbench import L, fl, block, finish, assemble, prog, fins, va, ix, IO, CH, VTX, IDX, LIST, LEND, FPC, STAMP
NC, ROWS = 8, 32                                                                    # the squares are ordered in 4 columns of 8, so a corner is used again from the chip's memory of finished corners
VO = {'grid': 0, 'out': 33 * 33 * 8, 'quad': 2 * 33 * 33 * 8}; IP = {}
def vdata():
    v = b''.join(struct.pack('>4h', (i - 16) * 256, -(j - 16) * 256, 16384, 16384) for j in range(33) for i in range(33))
    v += b''.join(struct.pack('>4h', 20000 + i * 128, -(j - 16) * 256, 16384, 16384) for j in range(33) for i in range(33))
    return v + b''.join(struct.pack('>4h', x, y, 16384, 16384) for x, y in ((-16384, 16384), (16384, 16384), (-16384, -16384), (16384, -16384)))
def idata():
    P = lambda i, j: j * 33 + i; f = []; r = []; s = []
    for b in range(0, 32, NC):
        for j in range(ROWS):
            for i in range(b, b + NC): t = (P(i, j), P(i + 1, j), P(i, j + 1)), (P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)); f += t[0] + t[1]; r += t[0][::-1] + t[1][::-1]
            q = [x for i in range(b, b + NC + 1) for x in (P(i, j + 1), P(i, j))]; s += ([s[-1], q[0]] if s else []) + q
    n = [x for k in range(2048) for x in (k % 1000,) * 3]; o = b''
    for k, q in (('front', f), ('back', r), ('null', n), ('strip', s), ('quad', [0, 1, 2, 1, 3, 2])): o = o.ljust((len(o) + 127) // 128 * 128, b'\0'); IP[k] = (len(o), len(q)); o += struct.pack('>%dH' % len(q), *q)
    return o.ljust((len(o) + 3) // 4 * 4, b'\0')
VD, ID = vdata(), idata()
OUT = ['TEX0', 'TEX1', 'COL0', 'COL1', 'TEX2', 'TEX3', 'TEX4', 'TEX5', 'TEX6', 'TEX7']; OB = {'COL0': 0, 'COL1': 1, **{'TEX%d' % k: 14 + k for k in range(8)}}
def shader(n): return finish([assemble('MOV %s, v.pos' % o) for o in OUT[:n]] + [assemble('MUL HPOS, v.pos, c[256]')])
VP = {n: block(shader(n), 1, {}) for n in (0, 2, 4, 6, 8, 10)}; MASK = {n: 0x20 | sum(1 << OB[o] for o in OUT[:n]) for n in VP}
FPX = [prog([fins('MOV', 'R0', (0, 0, 0, 0))]), prog([fins('MOV', 'R0', 'TEX0')] + [fins('ADD', 'R0', 'R0', o) for o in OUT[1:8]])]; FPSIM = [0]; fpa = lambda k: (FPSIM[0] - IO + 256 * k) | 2 if FPSIM[0] else (FPC - CH + 256 * k) | 1
fpdata = lambda: b''.join(p.ljust(256, b'\0') for p in FPX)
# the registers of the first draws of the steps 8, 12 and 15 (frame2)
def surface(q, st, aa=0):
    d = 1 << aa; w, h = {'S': (1024, 1024), 'D': (960, 720), 'L': (960, 720)}[st]; w //= d; h //= d; A = 0x4000 if aa else 0
    q.m(0x194, 0xfeed0000); q.m(0x18c, 0xfeed0000); q.m(0x1b4, 0xfeed0000, 0xfeed0000); q.m(0x198, 0xfeed0000)
    if st == 'S': q.m(0x208, 0xa0a0148 | A, 0x40, 0, 0x1bb0000, 0, 0x40); q.m(0x22c, 0x1000); q.m(0x220, 0)
    else: q.m(0x208, 0x9090148 | A, 0x1000, 0xf80000, 0x1260000, 0, 0x40); q.m(0x22c, 0x1400); q.m(0x220, 1)
    q.m(0x280, 0x40, 0x40, 0, 0); q.m(0x2b8, 0); q.m(0x200, w << 16, h << 16); q.m(0x1d88, h); q.m(0x1d7c, 0xffff0001 if aa else 0xffff0000); q.m(0x3b0, 0x101000); q.m(0x8c0, w << 16, h << 16); q.m(0xa00, w << 16, h << 16); q.m(0x394, 0, 0x3f800000)
    for _ in range(2): q.m(0xa20, fl(w / 2), fl(h / 2), 0, 0, fl(w / 2), fl(-h / 2), 0x3f800000, 0)
    return w * d / 2, h * d / 2
GAME = {'S': {0xa68: 1, 0x328: 0, 0x1ea8: 0, 0x1eac: 0, 0x1fec: 0, 0x324: 0, 0xa6c: 0x204, 0xa70: 1}, 'D': {0xa68: 0, 0x328: 1, 0x1ea8: 0xffff, 0x1eac: 0xff800005, 0x1fec: 0, 0x324: 0, 0xa6c: 0x204, 0xa70: 1}, 'L': {0xa68: 0, 0x328: 1, 0x1ea8: 0x200100, 0x1eac: 0xff800005, 0x1fec: 1, 0x324: 0x1010101, 0xa6c: 0x206, 0xa70: 0}}
ALL = {0x17cc: 1, 0x1d84: 3, 0x1d78: 1, 0x1fe8: 0, 0x183c: 1, 0x300: 1, 0x380: 0, 0x368: 0x1d01, 0x310: 0, 0x304: 0, 0xa74: 1, 0xa78: 0xc0000000, 0xa7c: 0xc1c80000, 0x1830: 0x405, 0x1834: 0x900, 0x330: 0x205, 0x334: 0x80, 0x338: 0xff, 0x32c: 0, 0x33c: 0x1e00, 0x340: 0x1e00, 0x344: 0x1e00, 0x1d60: 0x2000440}
START = {0x17cc: 1, 0x1d84: 3, 0x1d78: 1, 0x1fe8: 0, 0x183c: 0, 0x300: 1, 0x380: 0, 0x368: 0x1d01, 0x310: 0, 0x304: 0, 0xa74: 0, 0xa78: 0, 0xa7c: 0, 0x1830: 0x405, 0x1834: 0x901, 0x330: 0x207, 0x334: 0, 0x338: 0xff, 0x32c: 0xff, 0x33c: 0x1e00, 0x340: 0x1e00, 0x344: 0x1e00, 0xa68: 0, 0x328: 0, 0x1ea8: 0x1000100, 0x1eac: 0, 0x1fec: 0, 0x324: 0x1010101, 0xa6c: 0x201, 0xa70: 1}      # values after the start block; proved by check()
T = []
def test(name, st, geo, s=8, n=4, ref=None, out=0, tog=(), aa=0): T.append((name, st, geo, s, n, ref, out, tog, aa))
def tests():
    V = {'S': 'sun', 'D': 'depth', 'L': 'lit'}
    for st, o in (('S', 0), ('D', 0), ('L', 8)):
        N = V[st]; sz = (2, 4, 8, 16, 32) if st == 'S' else (2, 4, 8, 16)
        for s in sz: test('%s v%d' % (N, s), st, 'v', s, out=o)
        for g in 'hbot': test('%s %s%s' % (N, g, '8' if g != 't' else ''), st, g, 8 if g != 't' else .25, out=o)
        test(N + ' null', st, 'null', out=o); test(N + ' strip v8', st, 'strip', out=o, ref=N + ' v8'); test(N + ' fill', st, 'fill', n=3, out=o); test(N + ' fill hidden', st, 'fillh', n=3, out=o)
    for st, sz in (('S', (4, 8, 16, 32)), ('D', (8, 16))):                       # the same picture as squares of 2 x 2 samples in a regular grid (0x208: 4 samples, centered)
        for s in sz: test('%s v%d, 4 samples' % (V[st], s), st, 'v', s, ref='%s v%d' % (V[st], s), aa=1)
        test(V[st] + ' fill, 4 samples', st, 'fill', n=3, ref=V[st] + ' fill', aa=1); test(V[st] + ' h8, 4 samples', st, 'h', ref=V[st] + ' h8', aa=1); test(V[st] + ' b8, 4 samples', st, 'b', ref=V[st] + ' b8', aa=1)
    CNT = ('no pixel counter', ((0x17cc, 0),)); Z0 = ('no coarse depth test', ((0x1d84, 0),)); Z1 = ('no coarse stencil test', ((0x1d84, 1),)); PK = lambda v: ('shader packer %s' % ('on' if v else 'off'), ((0x1fec, v),)); NP = ('1fe8 on', ((0x1fe8, 1),)); FX = ('depth as whole numbers', ((0x3b0, 0x100000),)); NF = ('1d78 = 0', ((0x1d78, 0),)); CL = ('1d78 = 11', ((0x1d78, 0x11),))
    ST = lambda v: ('stencil test %s' % ('on' if v else 'off'), ((0x328, v),)); PO = lambda v: ('polygon offset %s' % ('on' if v else 'off'), ((0xa68, v),)); DI = ('no dithering', ((0x300, 0),)); TW = ('both sides', ((0x183c, 0),)); DB = ('depth bounds on', ((0x380, 1), (0x384, 0), (0x388, 0x3f800000))); FS = ('flat', ((0x368, 0x1d00),)); OM = ('output mask 0', ((0x1ff4, 0),)); NT = ('no colour target', ((0x220, 0),))
    Q = lambda v: ('1ea8 = %x' % v, ((0x1ea8, v),)); SC = ('1eac = ff800005', ((0x1eac, 0xff800005),)); CM = ('colour mask 0', ((0x324, 0),))
    for st, o, tg, gs in (('S', 0, (CNT, Z0, Z1, FX, PO(0), PK(1), NP, Q(0xffff), Q(0x200100), SC, NF, CL, OM, ST(1), DI, TW, DB, FS), ('v', 'fill')), ('D', 0, (CNT, Z0, ST(0), NT, Q(0), PK(1), NP, PO(1)), ('v', 'h', 'fill')), ('L', 8, (CNT, ST(0), PK(0), NP, CM, NF), ('v', 'h'))):
        for name, t in tg:
            for g in gs: r = '%s %s' % (V[st], g + '8' if g != 'fill' else g); test('%s, %s' % (r, name), st, g, n=3 if g == 'fill' else 4, ref=r, out=o, tog=t)
    for o in (0, 2, 4, 10):
        for g in 'vhbo': test('lit %s8, %d outputs' % (g, o), 'L', g, ref='lit %s8' % g, out=o)
tests(); assert 2 * len(T) <= 330, len(T)                                                # numbers 7808.. of the time stamps; one answer of the plugin holds 12288 letters
def draws(q, half, st, geo, s, n):
    """the timed part: n draws, each a little nearer to the camera (h: far behind)"""
    w, h = half
    for k in range(n):
        z = (.5 + .04 * k) if geo[-1] != 'h' else .01 + .01 * k; c = (s / w / 256, s / h / 256, z / 16384, 1 / 16384)
        if geo == 'o': c = (1 / 8192, s / h / 256, z / 16384, 1 / 16384)
        if geo[:4] == 'fill': c = (1 / 16384, 1 / 16384, z / 16384, 1 / 16384)
        q.m(0x1efc, 256, *[fl(x) for x in c]); g = {'b': 'back', 'null': 'null', 'strip': 'strip'}.get(geo, 'quad' if geo[:4] == 'fill' else 'front'); o, cnt = IP[g]; prim(q, 6 if g == 'strip' else 5, cnt)
def prim(q, p, cnt):
    r = []; a = 0
    while a < cnt: k = min(256, cnt - a) if p == 5 else min(256, cnt - a); r.append(k - 1 << 24 | a); a += k
    q.m(0x1808, p); q.ni(0x1824, r); q.m(0x1808, 0)
def pre(q, st, geo, s, out, tog, aa):
    half = surface(q, st, aa)
    for r, v in {**ALL, **GAME[st]}.items(): q.m(r, v)
    q.m(0x8e4, fpa(1 if out == 8 else 0)); q.m(0x1740, B.S8); q.w += VP[out][:-1]; q.m(0x1ff4, MASK[out]); q.m(0x32c, 0xff); q.m(0x1d8c, 0); q.m(0x1d94, 3); q.m(0x32c, 0)
    q.m(0x1680, va(VO['quad'])); q.m(0x1714, 0); ix(q, IP['quad'][0])
    if geo[-1] == 'h' : q.m(0xa6c, 0x207); q.m(0xa70, 1); q.m(0x328, 0); q.m(0x1efc, 256, *[fl(x) for x in (1 / 16384, 1 / 16384, .9 / 16384, 1 / 16384)]); prim(q, 5, 6); q.m(0xa6c, GAME[st][0xa6c]); q.m(0xa70, GAME[st][0xa70]); q.m(0x328, GAME[st][0x328])
    g = {'b': 'back', 'null': 'null', 'strip': 'strip'}.get(geo, 'quad' if geo[:4] == 'fill' else 'front'); q.m(0x1680, va(VO['out' if geo == 'o' else 'quad' if g == 'quad' else 'grid'])); q.m(0x1714, 0); ix(q, IP[g][0])
    for r, v in tog: q.m(r, v)
    return half
def build(home=B.HOME, part=None, first=0):
    q = L(); q.m(0x110, 0); S = T if part is None else part
    for k, (name, st, geo, s, n, ref, out, tog, aa) in enumerate(S):
        half = pre(q, st, geo, s, out, tog, aa); z = STAMP + 2 * (k + first); q.m(0x110, 0); q.m(0x1800, 0x01000000 | z << 4); draws(q, half, st, geo, s, n); q.m(0x110, 0); q.m(0x1800, 0x01000000 | z + 1 << 4)
        for r, v in tog:
            if r not in ALL and r not in GAME[st]: q.m(r, {0x384: 0, 0x388: 0x3f800000, 0x220: 1, 0x3b0: 0x101000, 0x1ff4: 0x20}[r])
    # everything back to the values after the start block of the game's library
    for me, v in B.RESTORE: q.m(me, *v)
    for r, v in START.items(): q.m(r, v)
    q.ni(0x1714, [0, 0, 0]); q.m(0x1fd8, 1); q.m(0x1fd8, 2); q.m(0x110, 0); q.w.append(0x20000000 | home); assert len(q.w) * 4 <= LEND - LIST, hex(len(q.w) * 4); return q.w
class Tool:
    """the parts cmdbench.run() and cmdcheck.check() use"""
JOBS = {'fill': 1, 'fillh': 1}
def rows(res, clock):
    med = lambda v: sorted(v)[len(v) // 2] if v else float('nan'); M = {t[0]: (med(v), t) for t, v in zip(T, res)}
    print('chip at %d MHz; cycles per triangle (2048 per draw), for fill: pixels per cycle; spread = middle half of the samples; in brackets the difference to the same test with the settings of the game' % clock)
    for t, v in zip(T, res):
        name, st, geo, s, n, ref, out, tog, aa = t
        if not v: print('%-44s no time stamps' % name); continue
        c = M[name][0] * clock / 1000; q = sorted(v); sp = (q[len(q) * 3 // 4] - q[len(q) // 4]) / M[name][0] * 100; r = ' (%+6.1f %% time than "%s")' % ((M[name][0] / M[ref][0] - 1) * 100, ref) if ref else ''
        px = n * (1024 * 1024 if st == 'S' else 960 * 720); print('%-44s %9.0f ns  %s  spread %4.1f %%%s' % (name, M[name][0], '%6.2f pixels per cycle' % (px / c) if geo[:4] == 'fill' else '%6.2f cycles per triangle' % (c / (2048 * n)), sp, r))
def install():
    """puts the tests into cmdbench so that its run() does the work on the console"""
    B.T[:] = [(t[0], 1, None, None, None) for t in T]; B.VDATA = VD; B.IDATA = ID; B.FP = [p.ljust(256, b'\0') for p in FPX]; B.build = build
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
    if A and A[0] == 'list':
        for t in T: print('%-44s %s %-6s size %5.2f draws %d outputs %d 4 samples %d  %s  compared with %s' % (t[0], t[1], t[2], t[3], t[4], t[6], t[8], ' '.join('%x=%x' % x for x in t[7]), t[5]))
        w = build(); print(len(T), 'tests,', len(w) * 4, 'bytes of commands,', len(VD), 'bytes of vertices,', len(ID), 'bytes of indices,', len(fpdata()), 'bytes of pixel programs')
    elif A and A[0] == 'check': import cmdcheck; install(); cmdcheck.check(B)
    elif A and A[0] == 'sim':                                 # what the simulator counts for every test: triangles in / turned away / without a pixel / drawn, pixels, visible pixels
        import subprocess; H = '@BO3@/build/wf2/mem/sim/'; FPSIM[0] = 0x39250000; print('%-40s %7s %7s %7s %7s | %9s %9s %9s' % ('test', 'tri', 'away', 'empty', 'drawn', 'pixels', 'in quads', 'visible'))
        for p in range(0, len(T), 44):
            P = T[p:p + 44]; w = build(part=P, first=2)
            for n, b in (('l', struct.pack('>%dI' % len(w), *w)), ('v', VD), ('i', ID), ('f', fpdata())): open(H + n + '.bin', 'wb').write(b)
            r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/mem/sim && ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 2 -mem %x=l.bin -mem %x=v.bin -mem %x=i.bin -mem %x=f.bin -start 0x%x -stat t | tail -5' % (LIST, VTX, IDX, FPSIM[0], LIST)], capture_output=True, text=True, stdin=subprocess.DEVNULL); print((r.stdout[-300:] if 'stop' in r.stdout else '') + r.stderr[-300:], end='')
            D = [l.split() for l in open(H + 't_draws.txt')]; ix_ = {n: i for i, n in enumerate(D[0])}
            for k, t in enumerate(P):
                R = [d for d in D[1:] if int(d[ix_['step']]) == k + 2]; g = lambda n: sum(int(d[ix_[n]]) for d in R); print('%-40s %7d %7d %7d %7d | %9d %9d %9d  draws %d' % (t[0], g('tri'), g('cull'), g('empty'), g('drawn'), g('raster'), 4 * g('quads'), g('visible'), len(R)))
    else:
        install(); from remote import send; from ps3 import ftp; import ldfile; f = ftp(); force = 'force' in A; A = [a for a in A if a != 'force']
        try: res = B.run(send, f, ldfile.load, int(A[0]) if A else 12, int(A[1]) if len(A) > 1 else 0, force)
        finally: f.quit()
        clock = float(A[2]) if len(A) > 2 else 500; rows(res, clock); import json; json.dump({t[0]: v for t, v in zip(T, res)}, open('@BO3@/build/wf2/mem/setbench_%d.json' % clock, 'w', newline='\n'), indent=0)
