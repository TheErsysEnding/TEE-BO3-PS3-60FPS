"""Small interpreter for the job programs (reads the text of the disassembler): enough to test new code with made up data
emu.py -> tests the additions of build.py: all write positions, both ways, several models, transfers"""
import re, struct, random, sys; sys.stdout.reconfigure(encoding='utf8', errors='replace')
M32 = 0xffffffff; s32 = lambda v: v - (1 << 32) if v >> 31 else v; s16 = lambda v: (v & 0xffff) - ((v & 0x8000) << 1)
def W(b): return struct.unpack('>4I', b)
def P(w): return struct.pack('>4I', *[x & M32 for x in w])
def sp(v): return P([v] * 4)
class Spu:
    def __init__(s, name, mem=None):
        s.I = {}; s.name = name
        for l in open('@BO3@/build/spe/%s.txt' % name, encoding='utf8', errors='replace'):
            m = re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*(?:#.*)?$', l)
            if m: s.I[int(m[1], 16)] = (m[2], m[3].replace('\t', ''))
        d = open('@BO3@/build/spe/%s.bin' % name, 'rb').read(); s.ls = bytearray(random.Random(1).randbytes(0x40000)); s.ls[0x4000:0x4000 + len(d)] = d
        s.r = [bytes(random.Random(i).randbytes(16)) for i in range(128)]; s.r[1] = sp(0x3ff00); s.mem = mem if mem is not None else {}; s.ch = {}; s.log = []; s.hook = {}; s.n = 0
    def w0(s, r): return W(s.r[r])[0]
    def set(s, r, v): s.r[r] = sp(v)
    def rd(s, a): a &= 0x3fff0; return bytes(s.ls[a:a + 16])
    def wr(s, a, b): a &= 0x3fff0; s.ls[a:a + 16] = b
    def eaget(s, ea, n): return bytes(s.mem.get(ea + i, 0) for i in range(n))
    def eaput(s, ea, b):
        for i, x in enumerate(b): s.mem[ea + i] = x
    def cmd(s, c):
        ls, ea, n = s.ch[16], s.ch[18], s.ch[19]; c &= 0xff
        if c in (0x40, 0x41, 0x42): assert n <= 0x4000 and ls % 16 == ea % 16 and n % 16 == 0; s.ls[ls:ls + n] = s.eaget(ea, n); s.log.append(('get', ea, ls, n))
        elif c in (0x20, 0x21, 0x22): assert n <= 0x4000 and ls % 16 == ea % 16 and n % 16 == 0, (hex(ls), hex(ea), n); s.eaput(ea, s.ls[ls:ls + n]); s.log.append(('put', ea, ls, n))
        elif c == 0xd0: s.ls[ls:ls + 128] = s.eaget(ea & ~127, 128)
        elif c == 0xb4: s.eaput(ea & ~127, s.ls[ls:ls + 128])
        else: raise Exception('MFC %x' % c)
    def run(s, pc, stop, limit=200000):
        """runs from image address pc until one of the addresses in stop"""
        stop = {stop} if isinstance(stop, int) else set(stop); R = s.r
        while pc not in stop:
            s.n += 1; assert s.n < limit, 'zu lange'
            if pc in s.hook:
                q = s.hook[pc](s)
                if q is not None: pc = q; continue
            op, ar = s.I[pc]; A = ar.split(',') if ar else []; nx = pc + 4
            g = lambda k: int(A[k][1:]); im = lambda k: int(A[k], 0)
            def ad(k): m = re.match(r'(-?\w+)\(\$(\d+)\)', A[k]); return int(m[1], 0) + W(R[int(m[2])])[0]
            rel = lambda k: int(A[k], 16) if A[k].startswith('0x') else int(A[k], 0)
            if op in ('nop', 'lnop', 'hbrr', 'hbr', 'hbrp', 'hbra', 'dsync', 'sync', 'syncc'): pass
            elif op == 'il': R[g(0)] = sp(im(1))
            elif op == 'ila': R[g(0)] = sp(im(1))
            elif op == 'ilh': R[g(0)] = sp((im(1) & 0xffff) * 0x10001)
            elif op == 'ilhu': R[g(0)] = sp(im(1) << 16)
            elif op == 'iohl': R[g(0)] = P([x | im(1) & 0xffff for x in W(R[g(0)])])
            elif op in ('a', 'sf', 'and', 'or', 'andc', 'orc', 'nor', 'xor', 'ceq', 'cgt', 'clgt'):
                f = {'a': lambda x, y: x + y, 'sf': lambda x, y: y - x, 'and': lambda x, y: x & y, 'or': lambda x, y: x | y, 'andc': lambda x, y: x & ~y, 'orc': lambda x, y: x | ~y & M32, 'nor': lambda x, y: ~(x | y), 'xor': lambda x, y: x ^ y, 'ceq': lambda x, y: -(x == y), 'cgt': lambda x, y: -(s32(x) > s32(y)), 'clgt': lambda x, y: -(x > y)}[op]
                R[g(0)] = P([f(x, y) for x, y in zip(W(R[g(1)]), W(R[g(2)]))])
            elif op in ('ai', 'sfi', 'andi', 'ori', 'ceqi', 'cgti', 'clgti', 'shli', 'rotmi', 'mpyi', 'xori'):
                i = im(2); f = {'ai': lambda x: x + i, 'sfi': lambda x: i - x, 'andi': lambda x: x & i, 'ori': lambda x: x | i & M32, 'xori': lambda x: x ^ i & M32, 'ceqi': lambda x: -(x == i & M32), 'cgti': lambda x: -(s32(x) > i), 'clgti': lambda x: -(x > i & M32), 'shli': lambda x: x << i if i < 32 else 0, 'rotmi': lambda x: x >> (-i & 63) if (-i & 63) < 32 else 0, 'mpyi': lambda x: s16(x) * i}[op]
                R[g(0)] = P([f(x) for x in W(R[g(1)])])
            elif op in ('cg', 'addx'):
                if op == 'cg': R[g(0)] = P([x + y >> 32 for x, y in zip(W(R[g(1)]), W(R[g(2)]))])
                else: R[g(0)] = P([x + y + (z & 1) for x, y, z in zip(W(R[g(1)]), W(R[g(2)]), W(R[g(0)]))])
            elif op in ('cwd', 'cbd', 'chd', 'cdd', 'cwx'):
                t = (ad(1) if op != 'cwx' else s.w0(g(1)) + s.w0(g(2))) & 15; n = {'cbd': 1, 'chd': 2, 'cwd': 4, 'cwx': 4, 'cdd': 8}[op]; t &= -n; c = bytearray(range(16, 32)); c[t:t + n] = {1: b'\3', 2: b'\2\3', 4: b'\0\1\2\3', 8: bytes(range(8))}[n]; R[g(0)] = bytes(c)
            elif op in ('rotqby', 'rotqbyi'): n = (s.w0(g(2)) if op == 'rotqby' else im(2)) & 15; b = R[g(1)]; R[g(0)] = b[n:] + b[:n]
            elif op in ('rotqmby', 'rotqmbyi'): n = -(s.w0(g(2)) if op == 'rotqmby' else im(2)) & 31; b = R[g(1)]; R[g(0)] = (bytes(n) + b)[:16] if n < 16 else bytes(16)
            elif op in ('shlqbyi', 'shlqby'): n = (im(2) if op == 'shlqbyi' else s.w0(g(2))) & 31; b = R[g(1)]; R[g(0)] = (b[n:] + bytes(16))[:16] if n < 16 else bytes(16)
            elif op == 'shufb':
                x = R[g(1)] + R[g(2)]; o = []
                for c in R[g(3)]: o.append(0 if c >> 6 == 2 else 0xff if c >> 5 == 6 else 0x80 if c >> 5 == 7 else x[c & 31])
                R[g(0)] = bytes(o)
            elif op == 'selb': R[g(0)] = P([c & b | ~c & a for a, b, c in zip(W(R[g(1)]), W(R[g(2)]), W(R[g(3)]))])
            elif op == 'fsm': v = s.w0(g(1)); R[g(0)] = P([-(v >> 3 - i & 1) for i in range(4)])
            elif op == 'fsmbi': v = im(1); R[g(0)] = bytes(255 * (v >> 15 - i & 1) for i in range(16))
            elif op == 'lqd': R[g(0)] = s.rd(ad(1))
            elif op == 'lqx': R[g(0)] = s.rd(s.w0(g(1)) + s.w0(g(2)))
            elif op == 'lqr': R[g(0)] = s.rd(rel(1) + 0x4000)
            elif op == 'lqa': R[g(0)] = s.rd(rel(1))
            elif op == 'stqd': s.wr(ad(1), R[g(0)])
            elif op == 'stqx': s.wr(s.w0(g(1)) + s.w0(g(2)), R[g(0)])
            elif op == 'stqr': s.wr(rel(1) + 0x4000, R[g(0)])
            elif op == 'br': nx = rel(0)
            elif op == 'brsl': R[g(0)] = P([pc + 0x4004, 0, 0, 0]); nx = rel(1)
            elif op == 'brz': nx = rel(1) if not s.w0(g(0)) else nx
            elif op == 'brnz': nx = rel(1) if s.w0(g(0)) else nx
            elif op == 'bi': nx = (s.w0(g(0)) & 0x3fffc) - 0x4000
            elif op == 'bisl': t = (s.w0(g(1)) & 0x3fffc) - 0x4000; R[g(0)] = P([pc + 0x4004, 0, 0, 0]); nx = t
            elif op == 'biz': nx = (s.w0(g(1)) & 0x3fffc) - 0x4000 if not s.w0(g(0)) else nx
            elif op == 'heqi': assert s32(s.w0(g(1))) != im(2), 'halt bei %x' % pc
            elif op == 'wrch':
                c = int(A[0][3:]); s.ch[c] = s.w0(g(1))
                if c == 21: s.cmd(s.ch[21])
            elif op == 'rdch': R[g(0)] = P([0, 0, 0, 0])
            else: raise Exception('%x %s %s' % (pc, op, ar))
            pc = nx
        return pc
def test_bones(n, c):
    ok = 0; rnd = random.Random(5); pool = 0x384d6500; vram = 0x050d6000
    for sh in range(0, 64, 4):
        for bones in (1, 17, 59, 122, 123, 142, 255):
            for full, lim in ((0, 0x379b00), (1, 0x379b00), (0, 0x3c0000), (1, 0)):
                for z in (0, 1):
                    s = Spu('new/' + n); off = 128 * rnd.randrange(2000 - 60); part, st, cx, dc = 0x38000 + 4 * rnd.randrange(4), 0x38100 + 16 * rnd.randrange(4) + 4 * rnd.randrange(4), 0x38400 + 4 * rnd.randrange(4), 0x38500; cur = 0x39000 + sh; end = cur + (rnd.choice((32, 36, 400)) if not full else rnd.choice((0, 4, 28)))
                    p32 = lambda a, v: s.ls.__setitem__(slice(a, a + 4), struct.pack('>I', v)); g32 = lambda a: struct.unpack_from('>I', s.ls, a)[0]
                    p32(part, off); s.ls[part + 13] = bones; p32(st + 160, cx); p32(cx + 4, end); p32(cx + 8, cur); p32(cx + 12, 0x4000 + 0x3f0); p32(dc + 8, 0x80000000 | vram)
                    s.wr(c['POOL'] + 0x4000, sp(pool)); s.wr(c['DESC'] + 0x4000, sp(dc)); tb = 0x38800 + 4 * rnd.randrange(4); s.wr(c['TABLE'] + 0x4000, sp(tb)); p32(tb + 608, lim); new = 0x3a010 + sh
                    def more(s_): assert s_.w0(3) == cx and s_.w0(4) == 8; p32(cx + 8, new); p32(cx + 4, new + 1000); s_.set(3, 0); return (s_.w0(0) & 0x3fffc) - 0x4000
                    s.hook[0x3f0] = more; s.set(81, part); s.set(84, st); keep = {r: s.r[r] for r in range(83, 128) if r != 85}; before = bytes(s.ls)
                    s.run(c['BONES'], c['DONE']); at = new if full else cur; w = [g32(at + 4 * i) for i in range(8)]; few = bones <= 122 and lim == 0x379b00
                    want = [(pool + 0x379b00 - 0x30000000 + off // 128 * 144 + 8) | 2, 0, 0, 0, 0, 0, 0, 0] if few else [0x80900, vram + off, 0x1bb11, 0x40910, 0x4000, 0x40918, 0x4000001, 0]
                    assert w == want, (['%x' % x for x in w], ['%x' % x for x in want]); assert g32(cx + 8) == at + 32 and s.w0(80) == cx and s.w0(85) == off and all(s.r[r] == v for r, v in keep.items())
                    ch = {i & ~3 for i in range(0x40000) if s.ls[i] != before[i]} - set(range(at, at + 32, 4)) - {cx + 8, cx + 4} - set(range(c['sym']['flag'] + 0x4000, c['sym']['flag'] + 0x4010, 4)); assert not ch, [hex(x) for x in ch]
                    s.set(81, cx + 8); s.set(82, z); x = g32(cx + 8); s.run(c['BITS'], c['BITS'] + 0x64); assert (g32(x), g32(x + 4), g32(cx + 8)) == (0x41ff8, (not z) + 2 * few, x + 8), (hex(g32(x)), g32(x + 4)); ok += 1
    print(n, 'Zeichenteil:', ok, 'Faelle richtig')
def test_skin(c):
    ok = 0; rnd = random.Random(7)
    for t in range(60):
        s = Spu('new/r_model_skin'); sy = c['sym']; ctx = 0x3a000; pp = 0x1997400; pool = 0x384d6500; s.wr(c['CTX'] + 0x4000, sp(ctx)); s.ls[ctx + 360:ctx + 364] = struct.pack('>I', pp); s.eaput(pp + 0xca508, struct.pack('>I', pool)); s.r[1] = sp(0x3ff00)
        first = 128 * rnd.randrange(1900); off = first; N = []; s.set(97, 0x17700); s.set(94, first)
        for m in range(rnd.randrange(1, 6)):
            b = rnd.choice((1, 2, 3, 8, 16, 17, 49, 59, 122, 142)) if m < 2 else rnd.choice((1, 5, 18))
            if off - first + 48 * b > 9400: break
            N.append((off, b)); s.set(84, off - first); s.set(87, 3 * b); s.set(3, W(s.r[1])[0] + 32); s.r[0] = P([0x4000 + 0x3f0, 0, 0, 0]); keep = {r: s.r[r] for r in range(80, 128)}; before = bytes(s.ls); s.run(sy['skin_part'], c['NEXT']); assert s.w0(3) == W(s.r[1])[0] + 32 and s.w0(0) == 0x43f0 and all(s.r[r] == v for r, v in keep.items())
            ch = [i for i in range(0x40000) if s.ls[i] != before[i]]; assert min(ch) >= c['OUT'] and max(ch) < c['OUT'] + 0x3000, (hex(min(ch)), hex(max(ch))); total = off - first + 48 * b; off += 48 * b + 127 & ~127
        s.set(83, total); s.set(3, 0xc50d6000 + first); s.set(4, 0x17700); s.set(5, total); keep = {r: s.r[r] for r in range(80, 128)}; s.run(sy['skin_put'], 0x3f0); assert all(s.r[r] == v for r, v in keep.items()) and s.w0(1) == 0x3ff00
        assert s.log[0][:1] + s.log[0][1:] == ('put', 0xc50d6000 + first, 0x17700, total), s.log
        for o, b in N:                                                       # follow the call like the graphics chip does
            a = pool + 0x379b00 + o // 128 * 144 + 8; C = {}; k = 0
            while 1:
                w, = struct.unpack('>I', s.eaget(a, 4)); a += 4; k += 1; assert k < 5000
                if w == 0x20000: break
                if not w: continue
                assert w == 0x841efc, hex(w); V = struct.unpack('>33I', s.eaget(a, 132)); a += 132
                for i, v in enumerate(V[1:]): C[4 * V[0] + i] = v
            want = struct.unpack('>%dI' % (12 * b), s.eaget(0xc50d6000 + o, 48 * b)); assert tuple(C[i] for i in range(12 * b)) == want and len(C) == 32 * ((3 * b + 7) // 8), (o, b, len(C)); ok += 1
    print('r_model_skin:', ok, 'Modelle richtig')
if __name__ == '__main__':
    sys.path.insert(0, '@BO3@/src/spu'); import build; build.build()
    for n in ('r_draw_lit', 'r_draw_depth'): test_bones(n, build.P[n])
    test_skin(build.P['r_model_skin'])
