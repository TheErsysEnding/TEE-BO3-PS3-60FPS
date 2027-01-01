"""cmdbench.py [rounds] [scene] [clock]: what does every kind of command cost the graphics chip?   (cmdbench.py check = everything offline, cmdbench.py list = the tests; 'feed', 'jump', 'fifo' or 'off' in front of the numbers = another small set of tests)
The game stands in the pause menu. Once per picture the game calls a small command block of its start state (word 1987500 = offset of the block, read by 3c614c only).
This tool lets the word point to an own command list in free main memory (39180000..39272000, zero in all recordings): about 80 tests one after the other, each one between two
time stamps of the chip with the chip empty before and behind; at the end the list sets back every register and jumps into the block of the game. No code of the game is changed.
The tests draw into free chip memory (cdcdc000..cdf79000, zero in all recordings), the picture of the game stays as it is.
Each test: n times the same small job (a draw of 10 triangles, with one more command each time ...). Table: ns per job, chip cycles per job, difference to the test it is compared with."""
import sys, struct, re, time
sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/vp', '@BO3@/build/wf2/mem']
from vpx import assemble, encode; from vpgen import finish, block; from fpasm import prog, ins as fins
IO, CH = 0x30000000, 0xc0000000; WORD, HOME = 0x1987500, 0x1084
LIST, LEND, VTX, IDX, MEND = 0x39180000, 0x391f8000, 0x391f8000, 0x3923c000, 0x39272000
TEXA, TEXB, COL, DEP, VTXC, IDXC, FPC, CEND = 0xcdcdc000, 0xcdce8000, 0xcdd00000, 0xcde00000, 0xcdf00000, 0xcdf44000, 0xcdf7a000, 0xcdf7b000
AT = 0xd64000; COPY = [0x78630020, 0x78840020, 0x54a5f0be, 0x7ca903a6, 0x80040000, 0x90030000, 0x38840004, 0x38630004, 0x4200fff0, 0x7c0004ac, 0x4e800020]; WIPE = [0x78630020, 0x38000000, 0x5484f0be, 0x7c8903a6, 0x90030000, 0x38630004, 0x4200fff8, 0x7c0004ac, 0x4e800020]      # copy(to, from, bytes), wipe(at, bytes) with plain word accesses
STAMP, REPM, REPC, YES, NO, YESC, NOC = 7808, 8056, 1024, 8184, 8185, 1152, 1153          # numbers of the chip's reports: the ones the plugin uses for its own time stamps (gpu 1, off here); in the chip 1024..1153 (the game uses none there)
fl = lambda v: struct.unpack('>I', struct.pack('>f', v))[0]
class L:
    def __init__(s): s.w = []
    def m(s, me, *v): s.w += [len(v) << 18 | me, *[x & 0xffffffff for x in v]]
    def ni(s, me, v):
        for i in range(0, len(v), 1024): q = v[i:i + 1024]; s.w += [0x40000000 | len(q) << 18 | me, *q]
    def vp(s, name): s.w += VP[name][:-1]                       # without the RETURN: the chip knows one level of calls only
    def draw(s, n, first=0):
        q = []
        while n > 0: k = min(n, 256); q.append(k - 1 << 24 | first); first += k; n -= k
        s.m(0x1808, 5); s.ni(0x1824, q); s.m(0x1808, 0)
def shader(n):
    """vertex program with n instructions: position goes straight through, the rest is arithmetic that depends on itself"""
    if n == 1: T = ['MOV HPOS, v.pos']
    else: T = ['MOV R%d, v.pos' % (1 + k) for k in range(min(3, n - 1))] + ['MAD R1, R1, R2, R3'] * (n - 4) + ['MOV HPOS, v.pos']
    c = finish([assemble(t) for t in T]); assert len(c) == n; return c
VP = {n: block(shader(n), 1, {}) for n in (1, 4, 8, 16, 24, 32, 48, 64)}
VP['tex'] = block(finish([assemble('MUL TEX0, v.pos, c[257]'), assemble('MOV HPOS, v.pos')]), 1, {257: [1 / 16384, 1 / 16384, 0, 1]})      # 256 texels on 512 pixels
VP[16, 4] = block(shader(16), 0x107, {}); VP[16, 6] = block(shader(16), 0x707, {})
FP = [prog([fins('MOV', 'R0', (0, 0, 0, 0))]), prog([fins('TEX', 'R0', 'TEX0')]), prog([fins('TEX', 'R0', 'TEX0')])]; fpa = lambda k: (FPC - CH + 128 * k) | 1
S8 = 0x10845             # vertex format as in the depth pass of the game: 4 x 16 bit, 8 bytes per vertex
ND, VS, IS = 128, 0x400, 0x200; TMAX = 80
def mesh_data():
    """vertices: ND strips outside of the picture, ND strips of small triangles inside, quads of 8 x 8 pixels; 16384 = half of the picture, 64 = one pixel"""
    v = bytearray(0x44000); P = lambda o, x, y: struct.pack_into('>4h', v, o, x, y, 8192, 16384)
    for i in range(ND):
        for j in range(TMAX + 2):
            P(i * VS + 8 * j, 20000 + 64 * (j // 2), -8000 + 64 * (j % 2) + 100 * i)
            P(0x20000 + i * VS + 8 * j, -15000 + 48 * (j // 2) + 5, -15000 + 48 * (j % 2) + 230 * i + 7)
        x, y = -15000 + 1800 * (i % 16), -15000 + 3000 * (i // 16)
        for j, (a, b) in enumerate(((0, 0), (0, 512), (512, 0), (512, 512))): P(0x40000 + 32 * i + 8 * j, x + a, y + b)
    P(0x42000, -16000, -16000); P(0x42008, -16000, 0); P(0x42010, 0, -16000); return bytes(v)
def index_data():
    """per draw: strip as list, front side (IS bytes each), the same turned round, then the quads, then the long lists for the size of the cache"""
    b = bytearray(); f = []; r = []
    for t in range(TMAX): a = (t, t + 1, t + 2) if t % 2 == 0 else (t + 1, t, t + 2); f += a; r += (a[1], a[0], a[2])
    for q in (f, r):
        for i in range(ND): b += struct.pack('>240H', *q).ljust(IS, b'\0')
    PLACE['quad'] = len(b)
    for i in range(ND): b += struct.pack('>6H', *[4 * i + k for k in (0, 1, 2, 2, 1, 3)])
    for k in CACHE:
        while len(b) % 128: b += b'\0\0'
        PLACE['c%d' % k] = len(b); n = 3072; b += struct.pack('>%dH' % n, *[j % k for j in range(n)])
    while len(b) % 4: b += b'\0\0'
    assert len(b) <= 0x36000, hex(len(b)); return bytes(b)
CACHE = (3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 36, 48); PLACE = {}; IDATA = index_data(); VDATA = mesh_data(); T = []           # T: name, group, jobs, compared with, body
def va(o, chip=0): return VTXC - CH + o if chip else VTX - IO + o | 0x80000000
def ix(q, o, chip=0): q.m(0x181c, (IDXC - CH if chip else IDX - IO) + o, 0x10 if chip else 0x11)
def test(name, n, body, ref=None, pre=None): T.append((name, n, ref, body, pre))
def tests():
    N = 64; tri = 10; k16 = [fl(v) for v in (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)]
    def surf(q, i, chip=0): q.m(0x1680, va(i * VS, chip))
    inv = lambda q: q.m(0x1714, 0); own = lambda q, i, chip=0: ix(q, i * IS, chip); k1 = lambda q: q.m(0x1efc, 0x104, *k16[:4]); k4 = lambda q: q.m(0x1efc, 0x104, *k16)
    rep = lambda q, i, c=0: q.m(0x1800, 0x01000000 | ((REPC if c else REPM) + i) << 4); clr = lambda q: q.m(0x17c8, 1); cond = lambda q, n: (q.m(0x100, 0), q.m(0x1e98, 0x02000000 | n << 4)); alw = lambda q: q.m(0x1e98, 0x01000000)
    chiprep = lambda q, on: q.m(0x1a8, 0x66626660 if on else 0xbad68000)
    def each(f, n=N, wrap=None):
        def g(q):
            if wrap: wrap(q, 1)
            for i in range(n): f(q, i)
            if wrap: wrap(q, 0)
        return g
    # 1. nothing but commands
    test('empty', 1, lambda q: None); test('NOP command', 512, each(lambda q, i: q.m(0x100, 0), 512)); test('jump to the next word', 128, each(lambda q, i: q.w.append(0x20000000 | LIST - IO + 4 * len(q.w) + 4), 128)); test('wait until idle', 64, each(lambda q, i: q.m(0x110, 0)))
    test('matrix, no draw', 128, each(lambda q, i: k4(q), 128)); test('invalidate vertex file, no draw', 128, each(lambda q, i: inv(q), 128)); test('clear + get report (main), no draw', N, each(lambda q, i: (clr(q), rep(q, i)))); test('clear + get report (chip), no draw', N, each(lambda q, i: (clr(q), rep(q, i, 1)), wrap=chiprep))
    test('condition true (main) + always, no draw', N, each(lambda q, i: (cond(q, YES), alw(q)))); test('condition true (chip) + always, no draw', N, each(lambda q, i: (cond(q, YESC), alw(q)), wrap=chiprep))
    # 2. one draw = 10 triangles outside of the picture, program of 1 instruction; what does each command between the draws add?
    D = lambda q: q.draw(3 * tri); base = 'draw'
    test(base, N, each(lambda q, i: D(q))); test('+ invalidate', N, each(lambda q, i: (inv(q), D(q))), base); test('+ index address (same)', N, each(lambda q, i: (ix(q, 0), D(q))), base); test('+ index address (own)', N, each(lambda q, i: (own(q, i), D(q))), base)
    test('+ invalidate + index address (own)', N, each(lambda q, i: (inv(q), own(q, i), D(q))), base); full = lambda q, i: (surf(q, i), inv(q), own(q, i)); F = 'surface: + vertex address + invalidate + index address'; test(F, N, each(lambda q, i: (full(q, i), D(q))), base)
    test('+ 1 constant', N, each(lambda q, i: (k1(q), D(q))), base); test('+ matrix', N, each(lambda q, i: (k4(q), D(q))), base); test('surface + 1 constant', N, each(lambda q, i: (k1(q), full(q, i), D(q))), F); test('surface + matrix', N, each(lambda q, i: (k4(q), full(q, i), D(q))), F)
    test('surface + clear + report (main) = depth pass', N, each(lambda q, i: (full(q, i), clr(q), D(q), rep(q, i))), F); test('surface + clear', N, each(lambda q, i: (full(q, i), clr(q), D(q))), F); test('surface + report (main)', N, each(lambda q, i: (full(q, i), D(q), rep(q, i))), F)
    test('surface + clear + report (chip)', N, each(lambda q, i: (full(q, i), clr(q), D(q), rep(q, i, 1)), wrap=chiprep), F)
    for n, y, c in (('true (main)', YES, None), ('false (main)', NO, None), ('true (chip)', YESC, chiprep), ('false (chip)', NOC, chiprep)): test('surface, condition %s' % n, N, each(lambda q, i, y=y: (cond(q, y), full(q, i), D(q), alw(q)), wrap=c), F)
    test('surface + 2 NOPs', N, each(lambda q, i: (q.m(0x100, 0), full(q, i), q.m(0x100, 0), D(q))), F)
    def fill(v, c=0):
        def p(q):
            clr(q)
            if v: q.m(0x183c, 0); q.m(0x1680, va(0x42000)); inv(q); ix(q, 0); q.draw(3); q.m(0x183c, 1); surf(q, 0); inv(q)
            if c: chiprep(q, 1)
            for i in range(N): rep(q, i, c)
            if c: q.m(0x110, 0); chiprep(q, 0)
        return p
    for v in (1, 0): test('surface, condition %s (main), each its own report' % ('true' if v else 'false'), N, each(lambda q, i: (cond(q, REPM + i), full(q, i), D(q), alw(q))), F, pre=fill(v))
    # 2b. the same with the reports in the chip's own memory (what would the 1350 conditions of a picture cost there?), and the price of the change of the report memory
    for v in (1, 0): test('surface, condition %s (chip), each its own report' % ('true' if v else 'false'), N, each(lambda q, i: (cond(q, REPC + i), full(q, i), D(q), alw(q)), wrap=chiprep), F, pre=fill(v, 1))
    test('report memory to the chip and back, no draw', N, each(lambda q, i: (chiprep(q, 1), chiprep(q, 0)))); test('surface, condition true (chip), report memory changed each time', N, each(lambda q, i: (chiprep(q, 1), cond(q, YESC), full(q, i), D(q), alw(q), chiprep(q, 0))), F)
    test('condition true (main) + always, no draw, each its own report', N, each(lambda q, i: (cond(q, REPM + i), alw(q))), pre=fill(1)); test('condition true (chip) + always, no draw, each its own report', N, each(lambda q, i: (cond(q, REPC + i), alw(q)), wrap=chiprep), pre=fill(1, 1))
    # 3. size of the draw (each one with its own vertices and indices)
    for t in (1, 2, 4, 20, 40, 80): test('surface, %d triangles outside' % t, N, each(lambda q, i, t=t: (full(q, i), q.draw(3 * t))), F)
    ins_ = lambda q, i: (q.m(0x1680, va(0x20000 + i * VS)), inv(q))
    test('surface, 40 tiny triangles turned away', N, each(lambda q, i: (ins_(q, i), own(q, ND + i), q.draw(120))), 'surface, 40 triangles outside'); test('surface, 40 tiny visible triangles', N, each(lambda q, i: (ins_(q, i), own(q, i), q.draw(120))), 'surface, 40 triangles outside')
    test('1 draw with 640 triangles in one', 1, lambda q: (full(q, 0), q.m(0x1808, 5), q.ni(0x1824, [30 - 1 << 24] * 64), q.m(0x1808, 0)))
    # 4. length of the vertex program, 40 triangles = 42 vertices per draw
    for n in (1, 4, 8, 16, 24, 32, 48, 64): test('surface, 40 triangles, vertex program %d' % n, N, each(lambda q, i: (full(q, i), q.draw(120))), 'surface, 40 triangles, vertex program 1' if n > 1 else None, pre=lambda q, n=n: q.vp(n))
    # 5. where the data lies: 40 triangles, program 1 and 16
    for a, v, x in (('indices in the chip', 0, 1), ('vertices in the chip', 1, 0), ('both in the chip', 1, 1)): test('surface, 40 triangles, ' + a, N, each(lambda q, i, v=v, x=x: (surf(q, i, v), inv(q), own(q, i, x), q.draw(120))), 'surface, 40 triangles outside')
    def streams(m):
        def p(q):
            q.vp((16, m))
            for k in ((1, 2, 8) + ((9, 10) if m == 6 else ())): q.m(0x1740 + 4 * k, S8)
        return p
    def st(q, i, m, chip):
        for z, k in enumerate((0, 1, 2, 8) + ((9, 10) if m == 6 else ())): q.m(0x1680 + 4 * k, va(((i + 17 * z) % ND) * VS, chip))
        inv(q); own(q, i); q.draw(120)
    off = lambda q: [q.m(0x1740 + 4 * k, 2) for k in (1, 2, 8, 9, 10)]
    for m in (4, 6):
        for c in (0, 1): test('surface, 40 triangles, program 16, %d streams (%s)' % (m, 'chip' if c else 'main'), N, (lambda f: lambda q: (f(q), off(q)))(each(lambda q, i, m=m, c=c: st(q, i, m, c))), 'surface, 40 triangles, vertex program 16', pre=streams(m))
    # 6. how many finished vertices does the chip keep? 3072 indices that run round k corners, program of 64 instructions
    for k in CACHE: test('%d corners in turn' % k, 3072, (lambda k: lambda q: (surf(q, 0), inv(q), ix(q, PLACE['c%d' % k]), q.draw(3072)))(k), pre=lambda q: q.vp(64))
    for c in (0, 1): test('3 corners in turn, program 1, indices %s' % ('chip' if c else 'main'), 3072, (lambda c: lambda q: (surf(q, 0), inv(q), ix(q, PLACE['c3'], c), q.draw(3072)))(c), pre=lambda q: q.vp(1))
    # 7. changes of material between small visible quads (8 x 8 pixels, one texture access)
    def tex(q, u, a): o = 32 * u; q.m(0x1a00 + o, a - CH, 0x98629); q.m(0x1a18 + o, 0x1000100); q.m(0x1840 + 4 * u, 0x100000); q.m(0x1a10 + o, 0x1aae4); q.m(0x1a08 + o, 0x10010101, 0x80060010); q.m(0x1a14 + o, 0x2062000)
    def prep(q): q.vp('tex'); q.m(0x1ff4, 0x4020); q.m(0xb40, 1); q.m(0x324, 0x1010101); q.m(0x183c, 0); q.m(0x8e4, fpa(1)); tex(q, 0, TEXA); q.m(0x1680, va(0x40000)); inv(q); ix(q, PLACE['quad']); q.m(0x1fd8, 1)
    M = 'quad 8x8, texture'; Q = lambda q, i: q.draw(6, 6 * i); n = ND; W = {M: lambda q, i: None, '+ pixel program': lambda q, i: q.m(0x8e4, fpa(1 + i % 2)), '+ pixel program + its register count': lambda q, i: (q.m(0x8e4, fpa(1 + i % 2)), q.m(0x1d60, 0x2000440)),
        '+ other texture': lambda q, i: tex(q, 0, (TEXA, TEXB)[i % 2]), '+ invalidate textures': lambda q, i: q.m(0x1fd8, 1), '+ matrix ': lambda q, i: k4(q), '+ vertex program of 32': lambda q, i: q.vp(32) if 0 else q.w.extend(VPX), '+ blending on/off': lambda q, i: q.m(0x310, i % 2),
        '+ depth writing on/off': lambda q, i: q.m(0xa70, i % 2), '+ side of the triangles on/off': lambda q, i: q.m(0x183c, i % 2), '+ attribute masks': lambda q, i: (q.m(0x1ff0, 1), q.m(0x1ff4, 0x4020)), '+ wait until idle': lambda q, i: q.m(0x110, 0),
        '+ report (main)': lambda q, i: (clr(q), rep(q, i)), 'all of it': lambda q, i: (q.m(0x8e4, fpa(1 + i % 2)), q.m(0x1d60, 0x2000440), tex(q, 0, (TEXA, TEXB)[i % 2]), k4(q), q.w.extend(VPX), inv(q))}
    for k, f in W.items(): test(k, n, each(lambda q, i, f=f: (f(q, i), Q(q, i)), n), None if k == M else M, pre=prep)
VPX = block(finish([assemble('MUL TEX0, v.pos, c[257]')] + [assemble('MAD R1, R1, R2, R3')] * 30 + [assemble('MOV HPOS, v.pos')]), 1, {})[:-1]       # 32 instructions with the same result as 'tex'
def normal(q):
    """state before every test: nothing is visible or written, program of 1 instruction, first surface"""
    q.m(0x324, 0); q.m(0x310, 0); q.m(0xa74, 1); q.m(0xa6c, 0x207); q.m(0xa70, 0); q.m(0x183c, 1); q.m(0x1ff4, 0x20); q.m(0x8e4, fpa(0)); q.m(0x1d60, 0x2000440); q.m(0x1740, S8); q.vp(1); q.m(0x1680, va(0)); q.m(0x1714, 0); ix(q, 0)
def build(home=HOME):
    q = L(); q.m(0x110, 0)
    q.m(0x194, 0xfeed0000); q.m(0x18c, 0xfeed0000); q.m(0x1b4, 0xfeed0000, 0xfeed0000); q.m(0x198, 0xfeed0000); q.m(0x208, 0x9090148, 0x800, COL - CH, DEP - CH, 0, 0x40); q.m(0x22c, 0x800); q.m(0x280, 0x40, 0x40, 0, 0); q.m(0x220, 1); q.m(0x2b8, 0)
    q.m(0x200, 512 << 16, 512 << 16); q.m(0x1d88, 512); q.m(0x1d7c, 0xffff0000); q.m(0x3b0, 0x101000); q.m(0x8c0, 512 << 16, 512 << 16); q.m(0xa00, 512 << 16, 512 << 16); q.m(0x394, 0, 0x3f800000)
    for _ in range(2): q.m(0xa20, fl(256), fl(256), 0, 0, fl(256), fl(-256), 0x3f800000, 0)
    q.m(0x304, 0); q.m(0x328, 0); q.m(0x1830, 0x405); q.m(0x1834, 0x900); q.m(0x300, 1); normal(q)
    # one report with pixels and one without, in main memory and in the chip
    for c, y, n in ((0, YES, NO), (1, YESC, NOC)):
        q.m(0x1a8, 0x66626660 if c else 0xbad68000); q.m(0x183c, 0); q.m(0x1680, va(0x42000)); q.m(0x1714, 0); ix(q, 0); q.m(0x17c8, 1); q.draw(3); q.m(0x1800, 0x01000000 | y << 4); q.m(0x110, 0); q.m(0x17c8, 1); q.m(0x1800, 0x01000000 | n << 4); q.m(0x110, 0)
    q.m(0x1a8, 0xbad68000)
    for k, (name, n, ref, body, pre) in enumerate(T):
        normal(q)
        if pre: pre(q)
        q.m(0x110, 0); q.m(0x1800, 0x01000000 | STAMP + 2 * k << 4); body(q); q.m(0x110, 0); q.m(0x1800, 0x01000000 | STAMP + 2 * k + 1 << 4)
    # back: values of the start block of the game's library (block at offset 0, which ran just before), taken from the recording by check()
    for me, v in RESTORE: q.m(me, *v)
    q.ni(0x1714, [0, 0, 0]); q.m(0x1fd8, 1); q.m(0x1fd8, 2); q.m(0x110, 0); q.w.append(0x20000000 | home); assert len(q.w) * 4 <= LEND - LIST, hex(len(q.w) * 4); return q.w
RESTORE = [(0x194, (0xfeed0000,)), (0x18c, (0xfeed0000,)), (0x1b4, (0xfeed0000, 0xfeed0000)), (0x198, (0xfeed0000,)), (0x200, (0, 0, 0x121, 0x40, 0, 0, 0, 0x40, 1, 0x80, 0x100, 0x40, 0)), (0x280, (0x40, 0x40, 0, 0)), (0x2b8, (0,)), (0x1d88, (0x1000,)), (0x3b0, (0x100000,)), (0x8c0, (0x10000000, 0x10000000)), (0xa00, (0x10000000, 0x10000000)), (0x394, (0, 0x3f800000)),
    (0xa20, (0x45000000, 0x45000000, 0x3f000000, 0, 0x45000000, 0x45000000, 0x3f000000, 0)), (0xa20, (0x45000000, 0x45000000, 0x3f000000, 0, 0x45000000, 0x45000000, 0x3f000000, 0)), (0x1d7c, (0xffff0000,)), (0x324, (0x1010101,)), (0x304, (0,)), (0x310, (0,)), (0x328, (0,)), (0xa6c, (0x201,)), (0xa70, (1,)), (0xa74, (0,)), (0x183c, (0,)), (0x1830, (0x405,)), (0x1834, (0x901,)), (0x300, (1,)),
    (0xb40, (0,)), (0x1ff0, (0xffff,)), (0x1ff4, (0x3fffff,)), (0x1a08, (0x30101,)), (0x1a1c, (0,)), (0x1a0c, (0x60000,)), (0x1a14, (0x2052000,)), (0x1e98, (0x1000000,))] + [(0x1740 + 4 * k, (2,)) for k in range(16)] + [(0x1680 + 4 * k, (0,)) for k in range(16)]
def tests_feed():
    """cmdbench.py feed ..: only the conditions; besides the two report memories of the game's library also the whole chip memory (object feed0000) at c90000, the 64 KB between two pictures of 720 rows (zero in all recordings)"""
    N = 64; T.clear(); FD = 0xc9000; full = lambda q, i: (q.m(0x1680, va(i * VS)), q.m(0x1714, 0), ix(q, i * IS)); D = lambda q: q.draw(30); alw = lambda q: q.m(0x1e98, 0x01000000); cond = lambda q, n: (q.m(0x100, 0), q.m(0x1e98, 0x02000000 | n << 4)); obj = lambda q, x: q.m(0x1a8, x)
    M = (('main', 0xbad68000, REPM), ('chip, 2048 numbers', 0x66626660, REPC), ('chip, feed0000', 0xfeed0000, FD))
    def each(f, x):
        def g(q):
            obj(q, x)
            for i in range(N): f(q, i)
            obj(q, 0xbad68000)
        return g
    def fill(v, x, n):
        def p(q):
            q.m(0x17c8, 1)
            if v: q.m(0x183c, 0); q.m(0x1680, va(0x42000)); q.m(0x1714, 0); ix(q, 0); q.draw(3); q.m(0x183c, 1); q.m(0x1680, va(0)); q.m(0x1714, 0)
            obj(q, x)
            for i in range(N): q.m(0x1800, 0x01000000 | n + i << 4)
            q.m(0x110, 0); obj(q, 0xbad68000)
        return p
    test('empty', 1, lambda q: None); F = 'surface: vertex address + invalidate + index address'; test(F, N, each(lambda q, i: (full(q, i), D(q)), 0xbad68000))
    for name, x, n in M:
        for v in (1, 0): test('condition %s (%s) + surface' % ('true' if v else 'false', name), N, each(lambda q, i, n=n: (cond(q, n + i), full(q, i), D(q), alw(q)), x), F, fill(v, x, n))
    for name, x, n in M: test('surface + clear + report (%s)' % name, N, each(lambda q, i, n=n: (full(q, i), q.m(0x17c8, 1), D(q), q.m(0x1800, 0x01000000 | n + i << 4)), x), F)
    test('report memory main -> feed0000 -> main', N, lambda q: [(obj(q, 0xfeed0000), obj(q, 0xbad68000)) for i in range(N)])
def tests_jump():
    """cmdbench.py jump ..: what does a jump in the stream cost (the reader of the chip starts again: 460 cycles without any work around it), how much of it and of the wait of a condition is hidden behind the work of the draws?
    A CALL with its RETURN is two jumps; the own list runs inside a call of the game already, and the chip knows one level only, so calls are built as two jumps."""
    N = 64; T.clear(); J = lambda i: 0x20000000 | LIST - IO + 4 * i; full = lambda q, i: (q.m(0x1680, va(i * VS)), q.m(0x1714, 0), ix(q, i * IS)); alw = lambda q: q.m(0x1e98, 0x01000000); cond = lambda q, n: (q.m(0x100, 0), q.m(0x1e98, 0x02000000 | n << 4)); obj = lambda q, x: q.m(0x1a8, x)
    def body(tri=10, jump=0, call=0, words=0, cnd=None, ob=None, pat=None):
        """jump = n: a jump to the next word behind every n-th draw; call = n: jump away and back behind every n-th draw, 'words' words of NOPs over there; cnd = first number of the conditions"""
        def g(q):
            far = []
            if ob: obj(q, ob)
            for i in range(N):
                if cnd is not None: cond(q, cnd + (i if pat is None else pat(i)))
                full(q, i); q.draw(3 * tri)
                if cnd is not None: alw(q)
                if jump and i % jump == jump - 1: q.w.append(J(len(q.w) + 1))
                if call and i % call == call - 1: far.append(len(q.w)); q.w.append(0)
            if ob: obj(q, 0xbad68000)
            if far:
                end = len(q.w); q.w.append(0)
                for k in far:
                    q.w[k] = J(len(q.w))
                    for _ in range(words // 2): q.m(0x100, 0)
                    q.w.append(J(k + 1))
                q.w[end] = J(len(q.w))
        return g
    def fill(v, x, n, prog=None):
        """64 reports: v(i) = with pixels or without"""
        def p(q):
            obj(q, x)
            for i in range(N):
                q.m(0x17c8, 1)
                if v(i): q.m(0x183c, 0); q.m(0x1680, va(0x42000)); q.m(0x1714, 0); ix(q, 0); q.draw(3); q.m(0x183c, 1)
                q.m(0x1800, 0x01000000 | n + i << 4)
            q.m(0x110, 0); obj(q, 0xbad68000); q.m(0x1680, va(0)); q.m(0x1714, 0)
            if prog: q.vp(prog)
        return p
    vpre = lambda n: (lambda q: q.vp(n)); F = 'surface (10 triangles, program 1)'; test('empty', 1, lambda q: None); test(F, N, body())
    for k in (1, 2, 4, 8, 16, 32): test('+ a jump behind every %s draw' % ('' if k == 1 else '%d.' % k), N, body(jump=k), F)
    for k in (1, 4, 16): test('+ jump away and back (= call, return) behind every %s draw' % ('' if k == 1 else '%d.' % k), N, body(call=k), F)
    test('+ call of 44 words, return, behind every 4. draw', N, body(call=4, words=44), F)
    for n in (16, 32, 64):
        H = 'surface (40 triangles, program %d)' % n; test(H, N, body(40), F, pre=vpre(n)); test(H + ' + jump', N, body(40, jump=1), H, pre=vpre(n)); test(H + ' + call, return', N, body(40, call=1), H, pre=vpre(n))
    yes = lambda i: True; no = lambda i: False
    for n, t in ((1, 10), (8, 40), (16, 40), (32, 40), (64, 40)):
        H = 'surface (%d triangles, program %d)' % (t, n)
        if n == 8: test(H, N, body(t), F, pre=vpre(n))
        for name, x, r in (('main', 0xbad68000, REPM), ('chip', 0x66626660, REPC)): test(H + ', condition true (%s)' % name, N, body(t, cnd=r, ob=x), H, pre=fill(yes, x, r, n))
    # what the light passes look like: of four surfaces in turn one is seen, three are skipped
    M = lambda i: i % 4 == 0
    for n in (16, 32):
        for name, x, r in (('main', 0xbad68000, REPM), ('chip', 0x66626660, REPC)): test('40 triangles, program %d, 1 of 4 seen (%s)' % (n, name), N, body(40, cnd=r, ob=x), None, pre=fill(M, x, r, n))
def tests_fifo():
    """cmdbench.py fifo ..: how far does the reader of the chip run ahead (how many words wait in front of the vertex stage)?  A row of equal draws, in its middle K jumps one after the other:
    the row gets longer only when the jumps take more time than the work that waits.  Then: how many small draws with a jump each fit into the shade of big triangles that keep the pixel stage busy?"""
    N = 128; T.clear(); J = lambda i: 0x20000000 | LIST - IO + 4 * i; full = lambda q, i: (q.m(0x1680, va(i % ND * VS)), q.m(0x1714, 0), ix(q, i % ND * IS)); vpre = lambda n: (lambda q: q.vp(n))
    def row(k, at=96, nops=0, tri=40):
        def g(q):
            for i in range(N):
                full(q, i)
                for _ in range(nops): q.m(0x100, 0)
                q.draw(3 * tri)
                if i == at - 1:
                    for _ in range(k): q.w.append(J(len(q.w) + 1))
        return g
    test('empty', 1, lambda q: None)
    for n, nops, K in ((8, 0, (0, 1, 2, 3, 4, 6, 8, 12, 16)), (8, 8, (0, 2, 4, 8, 12)), (64, 0, (0, 16, 32, 64, 96))):
        H = 'row of 128 (program %d, %d words per draw), ' % (n, 13 + 2 * nops); test(H + 'no jump', 1, row(0, nops=nops), None, pre=vpre(n))
        for k in K[1:]: test(H + '%d jumps behind the 96th' % k, 1, row(k, nops=nops), H + 'no jump', pre=vpre(n))
    def big(m, jump, seen, big=1):
        def g(q):
            q.vp('tex'); q.m(0x1ff4, 0x4020); q.m(0xb40, 1); q.m(0x324, 0x1010101); q.m(0x183c, 0); q.m(0x8e4, fpa(1)); q.m(0x1a00, TEXA - CH, 0x98629); q.m(0x1a18, 0x1000100); q.m(0x1840, 0x100000); q.m(0x1a10, 0x1aae4); q.m(0x1a08, 0x10010101, 0x80060010); q.m(0x1a14, 0x2062000)
            q.m(0x1680, va(0x42000)); q.m(0x1714, 0); ix(q, 0)
            for _ in range(8 * big): q.draw(3)
            for i in range(m):
                q.m(0x1680, va((0x20000 if seen else 0) + i % ND * VS)); q.m(0x1714, 0); ix(q, i % ND * IS); q.draw(30)
                if jump: q.w.append(J(len(q.w) + 1))
        return g
    for seen in (0, 1):
        for jump in (0, 1):
            for m in (8, 16, 32, 64):
                nm = '%d draws %s, each with a jump' if jump else '%d draws %s'; nm = nm % (m, 'of 10 tiny visible triangles' if seen else 'outside')
                test('8 big triangles + ' + nm, 1, big(m, jump, seen), '8 big triangles'); test(nm + ' alone', 1, big(m, jump, seen, 0))
    test('8 big triangles', 1, big(0, 0, 0))
def tests_off():
    """cmdbench.py off ..: between two draws of the light passes the game writes 'condition off, empty words, NOP, next condition'. The first command has no use (the next condition follows at once).
    What do the single parts cost, with the reports in main memory and in the chip?"""
    N = 64; T.clear(); full = lambda q, i: (q.m(0x1680, va(i * VS)), q.m(0x1714, 0), ix(q, i * IS)); alw = lambda q: q.m(0x1e98, 0x01000000); obj = lambda q, x: q.m(0x1a8, x)
    def body(tri, pat, n=0, x=0xbad68000):
        """pat: a = condition off, 0 = three empty words, n = NOP, c = own condition"""
        def g(q):
            obj(q, x)
            for i in range(N):
                for z in pat:
                    if z == 'a': alw(q)
                    elif z == '0': q.w += [0, 0, 0]
                    elif z == 'n': q.m(0x100, 0)
                    else: q.m(0x1e98, 0x02000000 | n + i << 4)
                full(q, i); q.draw(3 * tri)
            alw(q); obj(q, 0xbad68000)
        return g
    def fill(v, x, n, prog):
        def p(q):
            obj(q, x)
            for i in range(N):
                q.m(0x17c8, 1)
                if v(i): q.m(0x183c, 0); q.m(0x1680, va(0x42000)); q.m(0x1714, 0); ix(q, 0); q.draw(3); q.m(0x183c, 1)
                q.m(0x1800, 0x01000000 | n + i << 4)
            q.m(0x110, 0); obj(q, 0xbad68000); q.m(0x1680, va(0)); q.m(0x1714, 0); q.vp(prog)
        return p
    test('empty', 1, lambda q: None); names = (('c', 'condition'), ('nc', 'NOP, condition'), ('ac', 'off, condition'), ('anc', 'off, NOP, condition'), ('a0nc', 'off, 3 empty words, NOP, condition (= the game)'), ('0', '3 empty words'), ('n', 'NOP'), ('a', 'off'))
    for prog, t in ((1, 10), (16, 40), (32, 40)):
        H = 'program %d, %d triangles' % (prog, t); test(H, N, body(t, ''), None, pre=lambda q, p=prog: q.vp(p))
        for mem, x, r in (('chip', 0x66626660, REPC), ('main', 0xbad68000, REPM))[:2 if prog == 16 else 1]:
            for seen, v in (('all seen', lambda i: True), ('1 of 4 seen', lambda i: i % 4 == 0)):
                for pat, name in names[:5]: test('%s, %s (%s): %s' % (H, seen, mem, name), N, body(t, pat, r, x), H if pat == 'c' else '%s, %s (%s): condition' % (H, seen, mem), pre=fill(v, x, r, prog))
        for pat, name in names[5:]: test('%s: %s' % (H, name), N, body(t, pat), H, pre=lambda q, p=prog: q.vp(p))
FEED = 0xc0c90000
tests(); assert 2 * len(T) <= REPM - STAMP, len(T)
SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180)]
def run(send, f, load, R, sc, force=False, freeze=True):
    """-> per test the list of measured times in ns"""
    code = lambda a, W: 'code %x %s' % (a, ' '.join('%x' % x for x in W)); x, y, yaw = SC[sc]; on = 0; res = [[] for _ in T]; WI = AT + 0x40
    if freeze: import crowd; send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6)
    try:
        look = [LIST, LIST + 0x40000, VTX, IDX + 0x20000, MEND - 16, TEXA, COL, COL + 0x80000, DEP, VTXC, FPC]
        a = send(f, 'gpu 1; wait 200; gpu 0; r32 %x 1; %s' % (WORD, '; '.join('r32 %x 4' % z for z in look)), 14, 1); g = re.search(r'base (\d+) reports ([0-9a-f]+)', a); assert g and int(g[1]) == STAMP, 'time stamps of the plugin lie elsewhere: ' + a; rep = int(g[2], 16)
        q = re.search(r'%08x: ([0-9a-f]{8})' % WORD, a); assert q, a; home = int(q[1], 16); assert 0 < home < 0x4000 and home % 4 == 0, 'the word %x does not hold the offset of a block: %x' % (WORD, home)
        used = [hex(z) for z in look if '%08x: 00000000 00000000 00000000 00000000' % z not in a]; assert force or not used, 'this memory is not empty (another tool?): %s ; nothing was changed. With the word force behind the command it is overwritten.' % used
        w = build(home); lst = struct.pack('>%dI' % len(w), *w); fp = b''.join(p.ljust(128, b'\0') for p in FP).ljust(0x200, b'\0')
        load(f, [(LIST, lst), (VTX, VDATA), (IDX, IDATA), (MEND - 0x400, fp)]); a = send(f, '%s; %s; r32 %x 4; r32 %x 4; r32 %x 1; r32 %x 4' % (code(AT, COPY), code(WI, WIPE), AT, WI, LIST + 4 * len(w) - 4, MEND - 0x400), 14, 1)
        for z, W in ((AT, COPY[:4]), (WI, WIPE[:4]), (LIST + 4 * len(w) - 4, w[-1:]), (MEND - 0x400, struct.unpack('>4I', fp[:16]))): assert '%08x: %s' % (z, ' '.join('%08x' % v for v in W)) in a, a
        a = send(f, 'mcall %x %x %x %x; mcall %x %x %x %x; mcall %x %x %x %x; wait 200; r32 %x 4; r32 %x 4' % (AT, VTXC, VTX, len(VDATA), AT, IDXC, IDX, len(IDATA), AT, FPC, MEND - 0x400, len(fp), VTXC, FPC), 20, 1)
        for z, b in ((VTXC, VDATA), (FPC, fp)): assert '%08x: %s' % (z, b[:16].hex(' ', 4)) in a, a
        feed = any('feed0000' in t[0] for t in T)
        if feed: a = send(f, 'r32 %x 8; r32 %x 8; r32 %x 8' % (FEED, FEED + 0x8000, FEED + 0xffe0), 12, 1); assert len(re.findall('00000000', a)) >= 24, 'the 64 KB at c90000 are not empty: ' + a
        n = 2 * len(T); on = 1; send(f, 'w32 %x %x; wait 500' % (WORD, LIST - IO), 10, 1)
        if feed: a = send(f, 'r32 %x 8; r32 %x 4; r32 %x 4; where' % (FEED, FEED + 16 * 63, FEED + 16 * 64), 12, 1); print('reports written through feed0000 (time, number of pixels):', a.strip()[:300])
        for r in range(R):
            a = send(f, 'wait 130; r32 %x %x' % (rep + 16 * STAMP, 4 * n), 20, .7); q = re.search(r'%08x:((?: [0-9a-f]{8})+)' % (rep + 16 * STAMP), a); assert q, a[:400]; v = [int(z, 16) for z in q[1].split()]; t = [v[4 * k] << 32 | v[4 * k + 1] for k in range(n)]
            for k in range(len(T)):
                d = t[2 * k + 1] - t[2 * k]
                if 0 < d < 2e7: res[k].append(d)
    finally:
        if on: a = send(f, 'w32 %x %x; wait 600; r32 %x 1; mcall %x %x %x; mcall %x %x %x; mcall %x %x %x; where' % (WORD, home, WORD, WI, TEXA, CEND - TEXA, WI, LIST, MEND - LIST, WI, rep + 16 * STAMP, 16 * 384), 20, 1.5); print('own list is off, the memory is empty again' if '%08x: %08x' % (WORD, home) in a else 'ATTENTION: %x is not back: %s' % (WORD, a)); print(a.strip()[-90:])
        if on and any('feed0000' in t[0] for t in T): print(send(f, 'code %x %s; mcall %x %x 400; wait 300; r32 %x 4; r32 %x 4' % (WI, ' '.join('%x' % x for x in WIPE), WI, FEED, FEED, FEED + 0x3f0), 12, 1).strip()[-200:])
        if freeze: send(f, 'pad 150 0008; wait 700; where', 12, 1.5)
    return res
def table(res, clock):
    med = lambda v: sorted(v)[len(v) // 2] if v else float('nan'); M = {t[0]: med(v) for t, v in zip(T, res)}; e = M['empty']; N = {t[0]: t[1] for t in T}
    print('chip at %d MHz; ns and cycles for one job (the time of an empty test, %.0f ns, is taken off); spread = middle half of the samples' % (clock, e)); print('%-58s %5s %9s %8s %8s   %s' % ('test', 'jobs', 'ns', 'cycles', 'spread', 'more than ...'))
    for (name, n, ref, _, _), v in zip(T, res):
        if not v: print('%-58s no time stamps' % name); continue
        x = (M[name] - e) / n; s = sorted(v); sp = (s[len(s) * 3 // 4] - s[len(s) // 4]) / n; r = '%+7.1f ns %+7.1f cycles than "%s"' % (x - (M[ref] - e) / N[ref], (x - (M[ref] - e) / N[ref]) * clock / 1000, ref) if ref else ''; print('%-58s %5d %9.1f %8.1f %8.1f   %s' % (name, n, x, x * clock / 1000, sp, r))
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True); FEEDRUN = 'feed' in A; JUMPRUN = 'jump' in A; FIFORUN = 'fifo' in A; OFFRUN = 'off' in A; A = [a for a in A if a not in ('feed', 'jump', 'fifo', 'off')]
    if FEEDRUN: tests_feed()
    if JUMPRUN: tests_jump()
    if FIFORUN: tests_fifo()
    if OFFRUN: tests_off()
    if A and A[0] == 'check': import cmdcheck; cmdcheck.check(sys.modules['__main__'])
    elif A and A[0] == 'list':
        for t in T: print('%-62s n %4d  compared with %s' % t[:3])
        w = build(); print(len(T), 'tests,', len(w) * 4, 'bytes of commands,', len(VDATA), 'bytes of vertices,', len(IDATA), 'bytes of indices')
    else:
        TESTS = T; from remote import send; from ps3 import *; import ldfile; T = TESTS      # ps3 has a name T of its own
        force = 'force' in A; A = [a for a in A if a != 'force']; f = ftp()
        try: res = run(send, f, ldfile.load, int(A[0]) if A else 12, int(A[1]) if len(A) > 1 else 0, force)
        finally: f.quit()
        clock = float(A[2]) if len(A) > 2 else 500; table(res, clock); import json; json.dump({t[0]: v for t, v in zip(T, res)}, open('@BO3@/build/wf2/mem/cmdbench%s_%d.json' % ('_feed' if FEEDRUN else '_jump' if JUMPRUN else '_fifo' if FIFORUN else '_off' if OFFRUN else '', clock), 'w', newline='\n'), indent=0)
