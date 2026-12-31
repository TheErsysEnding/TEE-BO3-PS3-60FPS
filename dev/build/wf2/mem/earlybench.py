"""earlybench.py [rounds] [scene] [clock]: does the chip refuse pixels that fail the stencil or the depth test BEFORE it calculates their program, and in blocks of which size?
   (earlybench.py list = the tests, check = everything offline against the recording, sim = counts of the simulator)
Works like cmdbench.py and setbench.py: the game stands in the pause menu, the word 1987500 points for a moment to an own command list in free main memory; no code of the game is changed.
Drawn into the real colour and depth memory of the scene (f80000 / 1260000) at the very beginning of the picture; the game clears both afterwards.
Every test: clear depth and stencil, a far layer, then a chess board with squares of n x n pixels: marks in the stencil (or a nearer depth), made with KIL or with the alpha test; then ONE full area with a
program of 24 instructions is timed, and the chip's pixel counter says how many pixels passed. Half of the pixels are refused by the test: if the time falls to one half at squares of n pixels, the chip refuses blocks of n pixels."""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
import cmdbench as B, setbench as S
from cmdbench import L, fl, block, finish, assemble, prog, fins, va, ix, IO, CH, VTX, IDX, LIST, LEND, FPC, STAMP
W, H = 960, 720; FULL = W * H
chess = [fins('FRC', 'R0.xy', 'TEX0'), fins('SLT', 'R0.xy', 'R0', (.5, .5, .5, .5))]
MADS = lambda n: [fins('MOV', 'R%d' % k, 'TEX0') for k in range(3)] + [fins('MAD', 'R0', 'R0', 'R1', 'R2')] * (n - 3)
P = {'one': prog([fins('MOV', 'R0', (0, 0, 0, 0))]),
     'kil': prog(chess + [fins('ADD', 'R0.x', 'R0.x', '-R0.y', cc=1), fins('KIL', 'R0', no=1, cond=('NE', 'xxxx')), fins('MOV', 'R0', (0, 0, 0, 0))]),          # alive: squares a == b
     'alpha': prog(chess + [fins('ADD', 'R0.x', 'R0.x', '-R0.y'), fins('MUL', 'R0', 'R0.x', 'R0.x')]),                                                          # alpha 1: squares a != b, others 0
     'alpha16': prog(MADS(12) + chess + [fins('ADD', 'R0.x', 'R0.x', '-R0.y'), fins('MUL', 'R0', 'R0.x', 'R0.x')]),                                            # the same with 16 instructions, as long as the alpha part of the big wall of step 31
     'long': prog(MADS(24))}
CT = {'one': 0x2000440, 'kil': 0x20004c0, 'alpha': 0x2000440, 'alpha16': 0x3000440, 'long': 0x3000440}
PO, off = {}, 0
for k, b in P.items(): PO[k] = off; off += len(b) + 63 & ~63
FPB = b''.join(b.ljust(len(b) + 63 & ~63, b'\0') for b in P.values()); assert len(FPB) == off <= 0x400, off
FPSIM = [0]; fpa = lambda k: (FPSIM[0] - IO + PO[k]) | 2 if FPSIM[0] else (FPC - CH + PO[k]) | 1
VPW = block(finish([assemble('MUL R1, v.pos, c[257]'), assemble('ADD TEX0, R1, c[258]'), assemble('MUL HPOS, v.pos, c[256]')]), 1, {})
GAMESC, OWNSC = 0xff800005, 0xff010002; NOT80, EQ1, ALW = (0x205, 0x80, 0xff), (0x202, 1, 0xff), (0x207, 0, 0xff); KEEP, REPL, ZERO = 0x1e00, 0x1e01, 0
SIZES = (1, 2, 4, 8, 16, 32, 64); T = []
def test(name, pat=None, n=8, how='kil', val=1, depth=0, func=NOT80, sc=GAMESC, timed='long', blend=0, scull=3, want=None, ref=None, then=None, zf=0x206): T.append(dict(name=name, pat=pat, n=n, how=how, val=val, depth=depth, func=func, sc=sc, timed=timed, blend=blend, scull=scull, want=want, ref=ref, then=then, zf=zf))
def tests():
    A = 'nothing refused'; test(A, want=1); test('nothing refused, stencil test off', func=None, want=1, ref=A); test('all refused by the stencil', pat='all', val=0x80, want=0, ref=A); test('all refused by the depth', pat='all', depth=1, want=0, ref=A); test('depth test NEVER', want=0, ref=A, zf=0x200)
    for n in SIZES: test('depth, squares %d' % n, pat='chess', n=n, depth=1, want=.5 if n < 64 else 344064 / FULL, ref=A)
    for n in SIZES: test('stencil == mark, coarse test of the game, squares %d' % n, pat='chess', n=n, func=EQ1, want=.5 if n < 64 else 347136 / FULL, ref=A)
    for n in SIZES: test('stencil != 80 (coarse test fits), squares %d' % n, pat='chess', n=n, val=0x80, want=.5 if n < 64 else 344064 / FULL, ref=A)
    for n in (4, 8, 16, 32): test('stencil == mark, own coarse test, squares %d' % n, pat='chess', n=n, func=EQ1, sc=OWNSC, want=.5, ref=A)
    for n in (4, 8, 16, 32): test('stencil == mark, own coarse test, marks by alpha test, squares %d' % n, pat='chess', n=n, how='alpha', func=EQ1, sc=OWNSC, want=.5, ref=A)
    test('stencil != 80, no coarse stencil test, squares 16', pat='chess', n=16, val=0x80, scull=1, want=.5, ref=A)
    # the real form: today | pass 1 | pass 2
    R = 'real: one pass, blended'; test(R, blend=1, want=1); test('real: pass 1 (16 instructions, alpha test, marks)', n=4, func='mark', timed='alpha16', want=.5, ref=R); test('real: pass 1 without marks', n=4, func=NOT80, timed='alpha16', want=.5, ref=R)
    test('real: pass 2, blended, squares 4', pat='chess', n=4, how='alpha', func=EQ1, blend=1, want=.5, ref=R); test('real: pass 2, blended, cleans itself', pat='chess', n=4, how='alpha', func='clean', blend=1, want=.5, ref=R)
    # is the coarse memory still right afterwards? marks of the other test, then a full area with the test of the game: every pixel must come
    test('after own coarse test: full area must be complete', pat='chess', n=16, func=EQ1, sc=OWNSC, then='full', want=1, ref=A); test('the same, renewed by one cheap area', pat='chess', n=16, func=EQ1, sc=OWNSC, then='renew', want=1, ref=A)
    test('after marks 80 were cleaned: full area must be complete', pat='chess', n=16, val=0x80, then='clean', want=1, ref=A); test('one instruction, nothing refused', timed='one', want=1, ref=A)
tests(); assert len(T) <= 165
quad = lambda q: S.prim(q, 5, 6); SO, SCNT = S.IP['quad']
def sten(q, f, op=KEEP, wm=0):
    """stencil test: (function, number, mask) or None"""
    q.m(0x328, 1 if f else 0)
    if f: q.m(0x330, *f)
    q.m(0x32c, wm); q.m(0x33c, KEEP, KEEP, op)
def place(q, z, n): s = 1 / 16384; q.m(0x1efc, 256, *[fl(v) for v in (s, s, z * s, s)]); q.m(0x1efc, 257, *[fl(v) for v in (W / 2 * s / 2 / n, -H / 2 * s / 2 / n, 0, 0)]); q.m(0x1efc, 258, *[fl(v) for v in (W / 4 / n, H / 4 / n, 0, 0)])
def shade(q, k): q.m(0x8e4, fpa(k)); q.m(0x1d60, CT[k])
def pre(q, t):
    """everything before the timed area"""
    S.surface(q, 'L')
    for r, v in {**S.ALL, **S.GAME['L']}.items(): q.m(r, v)
    q.m(0x1eac, t['sc']); q.m(0x1740, B.S8); q.w += VPW[:-1]; q.m(0x1ff4, 0x4020); q.m(0x1680, va(S.VO['quad'])); q.m(0x1714, 0); ix(q, SO); q.m(0x183c, 0); q.m(0x324, 0); q.m(0x1fec, 0)
    q.m(0x32c, 0xff); q.m(0x1d8c, 0); q.m(0x1d94, 3); q.m(0x32c, 0)
    sten(q, None); shade(q, 'one'); q.m(0xa6c, 0x206); q.m(0xa70, 1); place(q, .3, 8); quad(q); q.m(0xa70, 0)                       # far layer: the surfaces of the scene
    if t['pat']:
        k = 'one' if t['pat'] == 'all' else t['how']; place(q, .6 if t['depth'] else .5, t['n']); shade(q, k)
        if k == 'alpha': q.m(0x304, 1); q.m(0x308, 0x204, 0)
        if t['depth']: q.m(0xa70, 1)
        else: sten(q, (0x207, t['val'], 0xff), REPL, 0xff)
        quad(q); q.m(0x304, 0); q.m(0xa70, 0)
    f = t['func']
    if t['then']:                                                    # something between the marks and the timed area
        sten(q, f if t['then'] != 'clean' else (0x202, 0x80, 0xff), KEEP if t['then'] != 'clean' else ZERO, 0 if t['then'] != 'clean' else 0xff); q.m(0x1d84, 3 if t['then'] != 'clean' else 1); place(q, .5, 8); shade(q, 'one'); quad(q); q.m(0x1d84, 3); q.m(0x1eac, GAMESC)
        if t['then'] == 'renew': q.m(0x1d84, 1); sten(q, NOT80); quad(q); q.m(0x1d84, 3)
        f = NOT80
    place(q, .5, t['n']); shade(q, t['timed']); q.m(0xa6c, t['zf']); q.m(0x1d84, t['scull'])
    if t['timed'] == 'alpha16': q.m(0x304, 1); q.m(0x308, 0x204, 0)
    if f == 'mark': sten(q, (0x202, 1, 0x80), REPL, 0x7f)            # weapon = 80 stays out; everything else gets the number 1
    elif f == 'clean': sten(q, EQ1, ZERO, 0xff)
    else: sten(q, f)
    if t['timed'] == 'long': q.m(0x324, 0x1010101); q.m(0x1fec, 1)
    if t['blend']: q.m(0x310, 1); q.m(0x314, 0x3020302, 0x3030303); q.m(0x320, 0x80068006)
def build(home=B.HOME, part=None, first=0):
    q = L(); q.m(0x110, 0); TT = T if part is None else part
    for k, t in enumerate(TT):
        pre(q, t); z = STAMP + 2 * (k + first); q.m(0x110, 0); q.m(0x17c8, 1); q.m(0x1800, 0x01000000 | z << 4); quad(q); q.m(0x110, 0); q.m(0x1800, 0x01000000 | z + 1 << 4); q.m(0x304, 0); q.m(0x310, 0)
    # everything back to the values after the start block of the game's library
    for me, v in B.RESTORE: q.m(me, *v)
    for r, v in {**S.START, 0x308: 0x207, 0x30c: 0, 0x314: 0x10001, 0x318: 0, 0x320: 0x80068006, 0x1d60: 0x2000440}.items(): q.m(r, v)
    q.ni(0x1714, [0, 0, 0]); q.m(0x1fd8, 1); q.m(0x1fd8, 2); q.m(0x110, 0); q.w.append(0x20000000 | home); assert len(q.w) * 4 <= LEND - LIST, hex(len(q.w) * 4); return q.w
def install(): B.T[:] = [(t['name'], 1, None, None, None) for t in T]; B.VDATA = S.VD; B.IDATA = S.ID; B.FP = [FPB]; B.build = build
def rows(res, cnt, clock):
    med = lambda v: sorted(v)[len(v) // 2] if v else float('nan'); M = {t['name']: med(v) for t, v in zip(T, res)}
    print('chip at %d MHz; full area = %d pixels, 24 instructions; share = time against the test named behind it' % (clock, FULL))
    for t, v, c in zip(T, res, cnt):
        if not v: print('%-72s no time stamps' % t['name']); continue
        s = sorted(v); c0 = sorted(set(c)); ok = '' if t['want'] is None or c0 == [round(FULL * t['want'])] else '   PIXELS: %d EXPECTED' % (FULL * t['want'])
        print('%-72s %8.0f ns  spread %5.0f  pixels passed %-16s %s%s' % (t['name'], med(v), s[len(s) * 3 // 4] - s[len(s) // 4], '/'.join(map(str, c0[:3])), 'share %.3f' % (M[t['name']] / M[t['ref']]) if t['ref'] else '', ok))
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
    if A and A[0] == 'list':
        for t in T: print(t)
        w = build(); print(len(T), 'tests,', len(w) * 4, 'bytes of commands,', len(S.VD), 'bytes of vertices,', len(S.ID), 'bytes of indices,', len(FPB), 'bytes of pixel programs'); sys.path.insert(0, '@BO3@/src'); import fpdis
        for k, b in P.items(): print(k); print('  ' + '\n  '.join(fpdis.dec(b)[0][:9]))
    elif A and A[0] == 'check': import cmdcheck; install(); cmdcheck.check(B)
    elif A and A[0] == 'sim':
        import subprocess; D_ = '@BO3@/build/wf2/mem/early/'; FPSIM[0] = 0x39250000; print('%-72s %9s %9s %9s' % ('test', 'expected', 'visible', 'refused'))
        for p in range(0, len(T), 44):
            Q = T[p:p + 44]; w = build(part=Q, first=2)
            for n, b in (('l', struct.pack('>%dI' % len(w), *w)), ('v', S.VD), ('i', S.ID), ('f', FPB)): open(D_ + n + '.bin', 'wb').write(b)
            r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/mem/early && ../sim/rsxsim ../../../../logs/snap/frame2/frame.cmd -t 2 -mem %x=l.bin -mem %x=v.bin -mem %x=i.bin -mem %x=f.bin -start 0x%x -stat t | tail -5' % (LIST, VTX, IDX, FPSIM[0], LIST)], capture_output=True, text=True, stdin=subprocess.DEVNULL); print((r.stdout[-300:] if 'stop' in r.stdout else '') + r.stderr[-300:], end='')
            D = [l.split() for l in open(D_ + 't_draws.txt')]; I = {n: i for i, n in enumerate(D[0])}
            for k, t in enumerate(Q):
                R = [d for d in D[1:] if int(d[I['step']]) == k + 2][:1]; vis = sum(int(d[I['visible']]) for d in R); print('%-72s %9d %9d   draws %d %s' % (t['name'], FULL * t['want'], vis, len(R), '' if vis == round(FULL * t['want']) else '  <-- other number'))
    else:
        install(); from remote import send as send0; from ps3 import ftp; import ldfile, re, json; CNT = [[] for _ in T]
        def send(f, c, *a):
            r = send0(f, c, *a); q = re.search(r'%08x:((?: [0-9a-f]{8})+)' % (REP[0] + 16 * STAMP), r) if REP[0] and c.startswith('wait 130; r32') else None
            g = re.search(r'base (\d+) reports ([0-9a-f]+)', r); REP[0] = int(g[2], 16) if g else REP[0]
            if q:
                v = [int(z, 16) for z in q[1].split()]
                for k in range(len(T)): CNT[k].append(v[8 * k + 6])
            return r
        REP = [0]; f = ftp(); force = 'force' in A; A = [a for a in A if a != 'force']
        try: res = B.run(send, f, ldfile.load, int(A[0]) if A else 10, int(A[1]) if len(A) > 1 else 0, force)
        finally: f.quit()
        clock = float(A[2]) if len(A) > 2 else 500; rows(res, CNT, clock); json.dump({t['name']: [v, c] for t, v, c in zip(T, res, CNT)}, open('@BO3@/build/wf2/mem/earlybench_%d.json' % clock, 'w', newline='\n'), indent=0)
