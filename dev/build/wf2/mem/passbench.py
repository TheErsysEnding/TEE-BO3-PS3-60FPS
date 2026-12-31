"""passbench.py [rounds] [scene] [clock]: the full screen passes that hang on the chip's own memory (first copy 45/0, depth copy 23, output 45/14): does it help to draw the same picture
as strips or blocks in another order, so that fewer pages of the memory are opened and closed?   (passbench.py list | check = everything offline | sim = pixels counted by the simulator)
Works like cmdbench.py / setbench.py: pause menu, own command list in free main memory at the very beginning of a picture, no code of the game is changed.
Reads and writes the real picture memories of the game with the real registers of these passes (the game writes all of them again later in the same picture);
the output pass writes into the display picture 02900000: the screen may flicker for the second of the test."""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
import cmdbench as B
from cmdbench import L, fl, block, finish, assemble, prog, fins, va, ix, IO, CH, VTX, IDX, LIST, LEND, FPC, STAMP
# target: size, 208.., 22c; source: 1a00.., 1a18, 1840, 1a08.., 1a14, b40
PASS = {'first': ((320, 360), (0x08080148, 0xa00, 0x520000, 0, 0, 0x40), 0x40, (0xf80000, 0x1a529), 0x3c002d0, 0x101000, (0x10010303, 0x80060070), 0x2024000, 1),
        'depth': ((960, 720), (0x0909014d, 0x1000, 0xca0000, 0, 0, 0x40), 0x40, (0x1260000, 0x1a529), 0x3c002d0, 0x101400, (0x10010303, 0x80060000), 0x1014000, 0),
        'out': ((1280, 1080), (0x0a0a0148, 0x1400, 0x2900000, 0x1260000, 0, 0x40), 0x1400, (0xf80000, 0x1a529), 0x3c002d0, 0x101000, (0x10010303, 0x80060000), 0x2024000, 1),
        'copy': ((960, 720), (0x09090148, 0x1000, 0xca0000, 0, 0, 0x40), 0x40, (0xf80000, 0x1a529), 0x3c002d0, 0x101000, (0x10010303, 0x80060000), 0x2024000, 1)}
T = []; V = bytearray(); PL = {}
def shape(size, s):
    """-> list of rectangles (x, y, w, h) in drawing order"""
    W, H = size
    if s == 'tri': return 'tri'
    if s == 'quad': return [(0, 0, W, H)]
    k, a = s[0], [int(z) for z in s[1:].rstrip('cz').split('x')]
    if k == 'v': return [(x, 0, min(a[0], W - x), H) for x in range(0, W, a[0])]
    if k == 'h': return [(0, y, W, min(a[0], H - y)) for y in range(0, H, a[0])]
    bw, bh = a if len(a) == 2 else (a[0], a[0]); X = range(0, W, bw); Y = range(0, H, bh); R = lambda x, y: (x, y, min(bw, W - x), min(bh, H - y))
    if s[-1] == 'c': return [R(x, y) for x in X for y in Y]                                                       # one column behind the other
    if s[-1] == 'z': return [R(x, y) for i, y in enumerate(Y) for x in (X if i % 2 == 0 else list(X)[::-1])]      # there and back
    return [R(x, y) for y in Y for x in X]
def place(size, s):
    """vertices of a shape (4 x 16 bit whole numbers: x, y, 0, 1): -> (offset, corners, kind)"""
    if (size, s) not in PL:
        r = shape(size, s); W, H = size; o = len(V)
        if r == 'tri': P = [(0, 0), (2 * W, 0), (0, 2 * H)]
        else: P = [p for x, y, w, h in r for p in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))]
        for x, y in P: V.extend(struct.pack('>4h', x, y, 0, 1))
        PL[size, s] = (o, len(P), 5 if r == 'tri' else 8)
    return PL[size, s]
def test(ps, s, ref=None, tex=1): T.append((ps + ' ' + s + ('' if tex else ', no reading'), ps, s, ref, tex)); place(PASS[ps][0], s)
def tests():
    for ps, S in (('out', ('tri', 'v32', 'v64', 'v128', 'v256', 'v640', 'h8', 'h16', 'h32', 'h64', 'h128', 'h360', 'b64x16', 'b32', 'b64', 'b128', 'b256', 'b64c', 'b128c', 'b64z', 'b128z', 'b256x64', 'b128x32')),
                  ('first', ('quad', 'v16', 'v32', 'v64', 'v160', 'h4', 'h8', 'h16', 'h32', 'h64', 'h180', 'b16', 'b32', 'b64', 'b32c', 'b64c', 'b32z')),
                  ('depth', ('quad', 'v32', 'v64', 'v128', 'v480', 'h8', 'h16', 'h32', 'h64', 'h360', 'b32', 'b64', 'b128', 'b64c', 'b64z')),
                  ('copy', ('quad', 'v32', 'v64', 'v128', 'v480', 'h8', 'h16', 'h32', 'h64', 'h360', 'b32', 'b64', 'b128', 'b64c', 'b64z'))):
        g = 'quad' if ps == 'out' else 'tri'; r = ps + ' ' + g; test(ps, g)
        for s in S: test(ps, s, r)
        for s in (g, 'v64', 'h16', 'b64'): test(ps, s, r if s == g else ps + ' ' + g + ', no reading', 0)
tests(); assert 2 * len(T) <= 248, len(T)
MAXC = max(n for o, n, k in PL.values()); ID = struct.pack('>%dH' % MAXC, *range(MAXC)); ID = ID.ljust((len(ID) + 3) // 4 * 4, b'\0'); VD = bytes(V)
VP = block(finish([assemble('MUL TEX0, v.pos, c[258]'), assemble('MUL R1, v.pos, c[256]'), assemble('MOV R2, v.pos'), assemble('ADD HPOS, R1, c[257]')]), 1, {})
FPX = [prog([fins('MOV', 'R0', (0, 0, 0, 0))]), prog([fins('TEX', 'R0', 'TEX0')])]; FPSIM = [0]; fpa = lambda k: (FPSIM[0] - IO + 128 * k) | 2 if FPSIM[0] else (FPC - CH + 128 * k) | 1
def pre(q, ps, s, tex):
    (w, h), S, zp, t0, ts, tp, ta, tf, b40 = PASS[ps]
    q.m(0x194, 0xfeed0000); q.m(0x18c, 0xfeed0000); q.m(0x1b4, 0xfeed0000, 0xfeed0000); q.m(0x198, 0xfeed0000); q.m(0x208, *S); q.m(0x22c, zp); q.m(0x280, 0x40, 0x40, 0, 0); q.m(0x220, 1); q.m(0x2b8, 0)
    q.m(0x200, w << 16, h << 16); q.m(0x1d88, h); q.m(0x1d7c, 0xffff0000); q.m(0x3b0, 0x101000); q.m(0x8c0, w << 16, h << 16); q.m(0xa00, w << 16, h << 16); q.m(0x394, 0, 0x3f800000)
    for _ in range(2): q.m(0xa20, fl(w / 2), fl(h / 2), 0, 0, fl(w / 2), fl(-h / 2), 0x3f800000, 0)
    q.m(0x324, 0x1010101); q.m(0x304, 0); q.m(0x310, 0); q.m(0x328, 0); q.m(0xa74, 0); q.m(0xa70, 0); q.m(0x183c, 0); q.m(0x300, 1)
    q.w += VP[:-1]; q.m(0x1740, B.S8); q.m(0x1efc, 256, *[fl(v) for v in (2 / w, -2 / h, 0, 0)]); q.m(0x1efc, 257, *[fl(v) for v in (-1, 1, 0, 1)]); q.m(0x1efc, 258, *[fl(v) for v in (1 / w, 1 / h, 0, 1)])
    q.m(0x1a00, *t0); q.m(0x1a18, ts); q.m(0x1840, tp); q.m(0x1a10, 0xaae4); q.m(0x1a08, *ta); q.m(0x1a14, tf); q.m(0xb40, b40)
    q.m(0x8e4, fpa(1 if tex else 0)); q.m(0x1ff4, 0x4020 if tex else 0x20); q.m(0x1d60, 0x2000400); q.m(0x1fd8, 1); o, n, k = place((w, h), s); q.m(0x1680, va(o)); q.m(0x1714, 0); ix(q, 0)
def draws(q, ps, s):
    o, n, k = place(PASS[ps][0], s); r = []; a = 0; st = 252 if k == 8 else 255
    while a < n: z = min(st, n - a); r.append(z - 1 << 24 | a); a += z
    q.m(0x1808, k); q.ni(0x1824, r); q.m(0x1808, 0)
START = {0x1d60: 0x2000440, 0x1840: 0x100000}
def build(home=B.HOME, part=None, first=0):
    q = L(); q.m(0x110, 0); S = T if part is None else part
    for k, (name, ps, s, ref, tex) in enumerate(S):
        pre(q, ps, s, tex); z = STAMP + 2 * (k + first); q.m(0x110, 0); q.m(0x1800, 0x01000000 | z << 4); draws(q, ps, s); q.m(0x110, 0); q.m(0x1800, 0x01000000 | z + 1 << 4)
    for me, v in B.RESTORE: q.m(me, *v)
    for r, v in EXTRA: q.m(r, v)
    q.ni(0x1714, [0, 0, 0]); q.m(0x1fd8, 1); q.m(0x1fd8, 2); q.m(0x110, 0); q.w.append(0x20000000 | home); assert len(q.w) * 4 <= LEND - LIST, hex(len(q.w) * 4); return q.w
EXTRA = [(0x22c, 0x40)]
def rows(res, clock):
    med = lambda v: sorted(v)[len(v) // 2] if v else float('nan'); M = {t[0]: med(v) for t, v in zip(T, res)}
    print('chip at %d MHz; spread = middle half of the samples; GB/s = bytes that the pass must read and write at least' % clock)
    for t, v in zip(T, res):
        name, ps, s, ref, tex = t
        if not v: print('%-28s no time stamps' % name); continue
        (w, h) = PASS[ps][0]; q = sorted(v); sp = (q[len(q) * 3 // 4] - q[len(q) // 4]) / M[name] * 100; by = 4 * w * h + (4 * 691200 if tex else 0)
        print('%-28s %8.4f ms  %6.2f pixels per cycle  %5.1f GB/s  spread %4.1f %%%s' % (name, M[name] / 1e6, w * h / (M[name] * clock / 1000), by / M[name], sp, '  %+6.1f %%  %+.4f ms' % ((M[name] / M[ref] - 1) * 100, (M[name] - M[ref]) / 1e6) if ref else ''))
def install(): B.T[:] = [(t[0], 1, None, None, None) for t in T]; B.VDATA = VD; B.IDATA = ID; B.FP = FPX; B.build = build
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
    if A and A[0] == 'list':
        for t in T: print('%-28s rectangles %5d  compared with %s' % (t[0], place(PASS[t[1]][0], t[2])[1] // 4, t[3]))
        w = build(); print(len(T), 'tests,', len(w) * 4, 'bytes of commands,', len(VD), 'bytes of vertices,', len(ID), 'bytes of indices')
    elif A and A[0] == 'check': import cmdcheck; install(); cmdcheck.check(B)
    elif A and A[0] == 'sim':
        import subprocess; H = '@BO3@/build/wf2/mem/sim/'; FPSIM[0] = 0x39250000; fp = b''.join(p.ljust(128, b'\0') for p in FPX)
        for p in range(0, len(T), 44):
            P = T[p:p + 44]; w = build(part=P, first=2)
            for n, b in (('l', struct.pack('>%dI' % len(w), *w)), ('v', VD), ('i', ID), ('f', fp)): open(H + n + '.bin', 'wb').write(b)
            r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/mem/sim && ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 2 -mem %x=l.bin -mem %x=v.bin -mem %x=i.bin -mem %x=f.bin -start 0x%x -stat t | tail -5' % (LIST, VTX, IDX, FPSIM[0], LIST)], capture_output=True, text=True, stdin=subprocess.DEVNULL); print((r.stdout[-300:] if 'stop' in r.stdout else '') + r.stderr[-300:], end='')
            D = [l.split() for l in open(H + 't_draws.txt')]; ix_ = {n: i for i, n in enumerate(D[0])}
            for k, t in enumerate(P):
                R = [d for d in D[1:] if int(d[ix_['step']]) == k + 2]; g = lambda n: sum(int(d[ix_[n]]) for d in R); W, h = PASS[t[1]][0]; print('%-28s triangles %6d drawn %6d pixels %8d (%s) in quads %8d draws %d' % (t[0], g('tri'), g('drawn'), g('raster'), 'exact' if g('raster') == W * h else 'WRONG', 4 * g('quads'), len(R)))
    else:
        install(); from remote import send; from ps3 import ftp; import ldfile; f = ftp(); force = 'force' in A; A = [a for a in A if a != 'force']
        try: res = B.run(send, f, ldfile.load, int(A[0]) if A else 10, int(A[1]) if len(A) > 1 else 0, force)
        finally: f.quit()
        clock = float(A[2]) if len(A) > 2 else 500; rows(res, clock); import json; json.dump({t[0]: v for t, v in zip(T, res)}, open('@BO3@/build/wf2/mem/passbench_%d.json' % clock, 'w', newline='\n'), indent=0)
