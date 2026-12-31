"""ppctest.py [elf name] [part folder] : runs rep.S (as built by partlive) and the game's own function 3e57f0 word by word in a small PowerPC interpreter:
switch off = the same command stream as the game's own function; switch on = memory object of the chip before and of the main memory behind the jump; fill = table; also with a full stream"""
import struct, sys, json, random
ELF = '@BO3@/build/%s.elf' % (sys.argv[1] if len(sys.argv) > 1 else 'bo3zmt33s'); E = open(ELF, 'rb').read(); PART = sys.argv[2] if len(sys.argv) > 2 else 'part'
S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(5)]; M64 = (1 << 64) - 1; M32 = (1 << 32) - 1
class CPU:
    def __init__(s, patch, code):
        s.m = {}; s.patch = patch; s.code = code; s.r = [0x1111111100000000 * (i % 7) + i for i in range(32)]; s.lr = s.ctr = 0; s.cr = [0] * 8; s.ca = 0; s.log = []; s.ext = {}; s.res = None
    def word(s, a):
        if a in s.patch: return s.patch[a]
        for b, c in s.code:
            if b <= a < b + len(c): return struct.unpack_from('>I', c, a - b)[0]
        for t, fl, o, v, p, fs, ms, al in S:
            if t == 1 and v <= a < v + fs: return struct.unpack_from('>I', E, o + a - v)[0]
        return None
    def r32(s, a):
        a &= M64; assert a < 1 << 32, 'address %x' % a; assert a % 4 == 0
        if a in s.m: return s.m[a]
        w = s.word(a); return 0 if w is None else w
    def w32(s, a, v): a &= M64; assert a < 1 << 32, 'address %x' % a; assert a % 4 == 0; s.m[a] = v & M32
    def r64(s, a): return s.r32(a) << 32 | s.r32(a + 4)
    def w64(s, a, v): s.w32(a, v >> 32 & M32); s.w32(a + 4, v & M32)
    def cmp(s, f, a, b): s.cr[f] = 8 if a < b else 4 if a > b else 2
    def run(s, pc, stop=0xdead0000, n=20000):
        s.lr = stop; r = s.r; sx = lambda v, b: v - (1 << b) if v >> (b - 1) & 1 else v
        while pc != stop:
            n -= 1; assert n, 'endless at %x' % pc
            if pc in s.ext: s.ext[pc](s); pc = s.lr; continue
            w = s.word(pc); assert w is not None, 'no code at %x' % pc; op = w >> 26; D = w >> 21 & 31; A = w >> 16 & 31; B = w >> 11 & 31; I = sx(w & 0xffff, 16); U = w & 0xffff; nx = pc + 4; a0 = r[A] if A else 0
            if op == 14: r[D] = a0 + I & M64
            elif op == 15: r[D] = a0 + (I << 16) & M64
            elif op == 12: x = (r[A] & M64) + (I & M64); r[D] = x & M64; s.ca = x >> 64
            elif op == 24: r[A] = r[D] | U
            elif op == 25: r[A] = r[D] | U << 16
            elif op == 11: s.cmp(D >> 2, sx(r[A] & M32, 32) if not D & 1 else sx(r[A], 64), I)
            elif op == 32: r[D] = s.r32(a0 + I)
            elif op == 33: r[A] = r[A] + I & M64; r[D] = s.r32(r[A])
            elif op == 36: s.w32(a0 + I, r[D])
            elif op == 37: r[A] = r[A] + I & M64; s.w32(r[A], r[D])
            elif op == 58 and w & 3 == 0: r[D] = s.r64(a0 + (I & ~3))
            elif op == 62 and w & 3 == 0: s.w64(a0 + (I & ~3), r[D])
            elif op == 62 and w & 3 == 1: x = r[A] + (I & ~3) & M64; s.w64(x, r[D]); r[A] = x
            elif op == 21:
                sh, mb, me = B, w >> 6 & 31, w >> 1 & 31; v = r[D] & M32; v = (v << sh | v >> 32 - sh) & M32 if sh else v; k = sum(1 << 31 - i for i in range(32) if (mb <= i <= me if mb <= me else i >= mb or i <= me)); r[A] = v & k
                if w & 1: s.cmp(0, sx(r[A], 64), 0)
            elif op == 30:
                sh = B | (w >> 1 & 1) << 5; mb = w >> 6 & 31 | (w >> 5 & 1) << 5; v = r[D]; v = (v << sh | v >> 64 - sh) & M64 if sh else v
                if w >> 2 & 7 == 0: r[A] = v & M64 >> mb
                elif w >> 2 & 7 == 1: r[A] = v & (M64 << 63 - mb & M64)
                else: raise SystemExit('rld %x at %x' % (w, pc))
            elif op == 18:
                d = sx(w & 0x3fffffc, 26); nx = pc + d
                if w & 1: s.lr = pc + 4
            elif op == 16:
                BO, BI = D, A; ok = True
                if not BO & 4: s.ctr = s.ctr - 1 & M64; ok = (s.ctr != 0) ^ bool(BO & 2)
                if not BO & 16: ok = ok and bool(s.cr[BI >> 2] >> 3 - (BI & 3) & 1) == bool(BO & 8)
                if ok: nx = pc + sx(w & 0xfffc, 16)
                if w & 1: s.lr = pc + 4
            elif op == 19:
                x = w >> 1 & 1023; BO, BI = D, A; ok = True
                if not BO & 4: s.ctr = s.ctr - 1 & M64; ok = (s.ctr != 0) ^ bool(BO & 2)
                if not BO & 16: ok = ok and bool(s.cr[BI >> 2] >> 3 - (BI & 3) & 1) == bool(BO & 8)
                t = s.lr if x == 16 else s.ctr if x == 528 else None; assert t is not None, 'xl %d' % x
                if ok: nx = t & ~3
                if w & 1: s.lr = pc + 4
            elif op == 31:
                x = w >> 1 & 1023; b = r[B]
                if x == 266 or x == 10 or x == 522: v = r[A] + b; r[D] = v & M64; s.ca = v >> 64
                elif x == 40 or x == 8: v = (~r[A] & M64) + b + 1; r[D] = v & M64; s.ca = v >> 64
                elif x == 444: r[A] = r[D] | b
                elif x == 32: s.cmp(D >> 2, r[A] & M32 if not D & 1 else r[A], b & M32 if not D & 1 else b)
                elif x == 0: s.cmp(D >> 2, sx(r[A] & M32, 32), sx(b & M32, 32))
                elif x == 20: s.res = a0 + b & M64; r[D] = s.r32(s.res)
                elif x == 150: s.w32(a0 + b, r[D]); s.cr[0] = 2
                elif x == 23: r[D] = s.r32(a0 + b)
                elif x == 339: r[D] = {8: s.lr, 9: s.ctr}[A]
                elif x == 467:
                    if A == 8: s.lr = r[D]
                    elif A == 9: s.ctr = r[D]
                elif x == 598: pass
                else: raise SystemExit('x31 %d at %x' % (x, pc))
                if x == 444 and w & 1: s.cmp(0, sx(r[A], 64), 0)
            else: raise SystemExit('op %d (%08x) at %x' % (op, w, pc))
            pc = nx
J = json.load(open(PART + '/live.json')) if PART == 'part' else None
b = open(PART + '/rep.bin', 'rb').read(); AT = int(J['at'], 16); W = int(J['work'], 16); sym = {}
import subprocess
for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', PART + '/rep.elf'], capture_output=True, text=True).stdout.splitlines():
    q = l.split()
    if len(q) == 3: sym[q[2]] = int(q[0], 16)
br = lambda a, t, l: 0x48000000 | t - a & 0x3fffffc | l; NEW = {0x3e57f0: br(0x3e57f0, sym['rep_list'], 0), 0x3ceb78: br(0x3ceb78, sym['rep_fill'], 1)}
CTX, PTR = 0x1f00000, 0x2c7dd80; BLOCK = 0x1997400; LST = 0x1e00000; JOB = 0x1d00000
def go(new, sw, base, left, entry='list', st=0x1c00000, empty=False):
    """-> words written into the stream, state"""
    c = CPU(NEW if new else {}, [(AT, b)]); c.m[W] = sw; c.m[W + 4] = sw; c.r[1] = 0xd0010000; start = 0x1b00000 if 0 else 0x3a000000; c.m[PTR] = CTX; c.m[CTX] = start; c.m[CTX + 4] = start + left; c.m[CTX + 8] = start; c.m[CTX + 12] = 0x1f00100; c.m[0x1f00100] = 0xf00f0; c.m[0x1f00104] = 0x77770000
    c.m[0x1947d00] = BLOCK; c.m[BLOCK + 0xdac78] = base; c.m[0x1987480] = 0x0a000000      # 1987480 = distance between address and offset
    c.m[LST + 0x14] = 0 if empty else 0x3b000000; c.m[LST + 8] = 5; c.m[LST + 4] = 9; full = [0]
    def cb(s):              # the library's function for a full stream: takes a new piece
        full[0] += 1; assert s.r[2] == 0x77770000 and s.r[3] & M32 == CTX; s.log.append(('full', s.r[4] & 255)); n = 0x3a100000 * full[0] if full[0] == 1 else 0x3a200000; s.m[CTX] = n; s.m[CTX + 4] = n + 0x1000; s.m[CTX + 8] = n; s.r[3] = 0; s.r[2] = 0x9999
        for k in (0, 4, 5, 6, 7, 8, 9, 10, 11, 12): s.r[k] = 0xaaaaaaaaaaaaaaaa
    def ext(name, ret=0):
        def f(s):
            s.log.append((name, [x & M32 for x in s.r[3:6]]))
            for k in (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12): s.r[k] = 0xbbbbbbbbbbbbbbbb
        return f
    c.ext = {0xf00f0: cb, 0x9083d0: ext('flush'), 0x428a8c: ext('target')}
    c.r[2] = 0x5555; c.r[3] = BLOCK if entry == 'list' else 0x1234; c.r[4] = LST if entry == 'list' else 0x5678; c.r[5] = 0x9abc; keep = list(c.r[13:32]); sp = c.r[1]
    if entry == 'list': c.run(0x3e57f0)
    else:
        w = c.word(0x3ceb78); d = w & 0x3fffffc; d -= 0x4000000 if d >> 25 else 0; c.run(0x3ceb78 + d)
    assert c.r[13:32] == keep and c.r[1] == sp and c.r[2] == 0x5555, 'registers changed'
    s = {a: v for a, v in c.m.items() if 0x3a000000 <= a < 0x3a300000}; return s, c
seq = lambda s: [s[a] for a in sorted(s)]
tests = 0
for base in (0, 0x3000):
    for left in (0x1000, 0x40, 0x14, 0x10, 0xc, 8, 4, 0):
        for empty in (False, True):
            o, co = go(0, 0, base, left, empty=empty); n, cn = go(1, 0, base, left, empty=empty)
            assert o == n and co.log == cn.log, ('switch off', base, left, empty); assert {a: v for a, v in co.m.items() if a < 0x3a000000} == {a: v for a, v in cn.m.items() if a < 0x3a000000}
            y, cy = go(1, 1, base, left, empty=empty); q = seq(y); assert q[:2] == [0x401a8, 0xfeed0000] and q[-2:] == [0x401a8, 0xbad68000], [hex(x) for x in q]
            mid = q[2:-2]; g = seq(o); g = g[:-1] if g and g[-1] == 0 else g      # the game writes a 0 behind the jump without counting it; ours comes there
            assert len(mid) == len(g), (mid, seq(o)); tests += 3
            if left == 0x1000 and base == 0: print('list, empty %d: game  ' % empty, ' '.join('%x' % x for x in seq(o)), '| own ', ' '.join('%x' % x for x in q), '| label', '%x -> %x' % (co.r32(0x3b000014), cy.r32(0x3b000014)))
            # the jump back of the finished commands must lead behind the jump: label = offset of the word behind the jump
            if not empty:
                lab = cy.r32(0x3b000014); pos = [a for a in sorted(y) if y[a] == (0x3b000000 - 0x0a000000 | 0x20000000)]; assert len(pos) == 1 and lab == (pos[0] + 4 - 0x0a000000 | 0x20000000), (hex(lab), [hex(p) for p in pos])
        for sw in (0, 1):
            f, cf = go(1, sw, base, left, 'fill'); assert cf.log[-1] == ('target', [0x1234, 0x5678, 0x9abc]), cf.log; q = seq(f); assert cf.m[W + 4] == sw; tests += 1
            if not sw: assert not q
            else:
                assert len(q) == 27 and q[7] == (0x4000 + base) << 4, [hex(x) for x in q]
                if left == 0x1000: print('fill, first number %x:' % base, ' '.join('%x' % x for x in q))
print(tests, 'runs, everything as wanted')
