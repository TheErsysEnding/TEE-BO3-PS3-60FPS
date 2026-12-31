"""condtest.py: the drawing function of the SPE jobs (depth, lit, figures) with the new rule 'report and condition only for more than T triangles',
run in the interpreter src/spu/emu.py: more than T triangles = the same commands as before; T or fewer = exactly the commands of a draw without a report number"""
import sys, re, struct, random; sys.path.insert(0, '@BO3@/src/spu')
import emu; from emu import Spu, sp, P, W, M32, s32
HERE = '@BO3@/build/wf2/mem/'
FN = {'r_draw_depth': (0xbc8280, 0xbd8), 'r_draw_lit': (0xb81e80, 0x1aa8), 'r_draw_lit_bsp': (0xba2500, 0x1240)}   # exe address of the image, function
MOVE, HINT = 0x18, 0x3c                                                                                            # places inside of the function
OLD = {'r_draw_depth': (0x040003d3, 0x12000f17), 'r_draw_lit': (0x040003d3, 0x12000e15), 'r_draw_lit_bsp': (0x040003d3, 0x12000f17)}
new = lambda T: (0x5c000353 | T << 14, 0x5934c3d3)                                                                # clgti $83,$6,T ; orc $83,$7,$83
H16 = lambda b: struct.unpack('>8H', b); PH = lambda v: struct.pack('>8H', *[x & 0xffff for x in v])
def xswd(R, A): w = W(R[A[1]]); return P([-(w[1] >> 31), w[1], -(w[3] >> 31), w[3]])
EXTRA = {'xswd': xswd, 'ahi': lambda R, A: PH([x + A[2] for x in H16(R[A[1]])]), 'andhi': lambda R, A: PH([x & A[2] for x in H16(R[A[1]])]), 'andbi': lambda R, A: bytes(x & A[2] & 255 for x in R[A[1]]),
         'mpyu': lambda R, A: P([(x & 0xffff) * (y & 0xffff) for x, y in zip(W(R[A[1]]), W(R[A[2]]))]), 'shl': lambda R, A: P([x << (y & 63) if y & 63 < 32 else 0 for x, y in zip(W(R[A[1]]), W(R[A[2]]))]),
         'rotm': lambda R, A: P([x >> (-y & 63) if (-y & 63) < 32 else 0 for x, y in zip(W(R[A[1]]), W(R[A[2]]))])}
def words(T): return [(b + f + o, w, n) for j, (b, f) in FN.items() for o, w, n in zip((MOVE, HINT), OLD[j], new(T))]
def make(job):
    s = Spu.__new__(Spu); s.I = {}; s.name = job
    for l in open(HERE + job + '.txt', encoding='utf8', errors='replace'):
        m = re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*(?:#.*)?$', l)
        if m: s.I[int(m[1], 16)] = (m[2], m[3].replace('\t', ''))
    d = open(HERE + job + '.bin', 'rb').read(); s.d = d; s.hook = {}
    for a, (op, ar) in s.I.items():
        if op in EXTRA:
            def h(z, a=a, f=EXTRA[op], A=[int(x.strip().lstrip('$'), 0) for x in ar.split(',')]): z.r[A[0]] = f(z.r, A); return a + 4
            s.hook[a] = h
    return s
def go(s, tri, num, mode, seed, T=None, room=1):
    r = random.Random(seed); s.ls = bytearray(0x40000); s.ls[0x4000:0x4000 + len(s.d)] = s.d; s.r = [bytes(r.randbytes(16)) for i in range(128)]; s.r[1] = sp(0x3ff00 - 16 * r.randrange(8)); s.mem = {}; s.ch = {}; s.log = []; s.n = 0; base, f = FN[s.name]
    p32 = lambda a, v: s.ls.__setitem__(slice(a, a + 4), struct.pack('>I', v & M32)); g32 = lambda a: struct.unpack_from('>I', s.ls, a)[0]
    ctx, st, mat, lst = 0x38000 + 16 * r.randrange(8), 0x38200 + 16 * r.randrange(8), 0x38400 + 16 * r.randrange(8), 0x38600 + 4 * r.randrange(8); cur = 0x39000 + 4 * r.randrange(8); end = cur + (4000 if room else 8)
    p32(st + 160, ctx); p32(ctx, 0x39000); p32(ctx + 4, end); p32(ctx + 8, cur); p32(ctx + 12, 0x43f0); p32(mat + 16, mode); p32(lst, 0); p32(lst + 4, 0x100 + 4 * r.randrange(999))
    q = 0x38800; a = [x for x in s.I if s.I[x][0] == 'lqr' and s.I[x][1].startswith('$17,') and f <= x < f + 0x60][0]; glob = int(s.I[a][1].split(',')[1], 16) + 0x4000; s.wr(glob, sp(q)); p32(q + 72, r.randrange(1 << 20) * 128)
    def more(z): p32(ctx + 8, 0x3a000); p32(ctx + 4, 0x3b000); z.set(3, 0); return (z.w0(0) & 0x3fffc) - 0x4000
    s.hook[0x3f0] = more; I = dict(s.I)
    if T is not None: s.I[f + MOVE] = ('clgti', '$83,$6,%d' % T); s.I[f + HINT] = ('orc', '$83,$7,$83')
    s.set(3, st); s.set(4, mat); s.set(5, lst); s.set(6, tri); s.set(7, num); s.set(8, 0); s.r[0] = P([0x4000 + 0x3f4, 0, 0, 0]); keep = {k: s.r[k] for k in [1] + list(range(80, 128))}
    s.run(f, 0x3f4); s.I = I; assert all(s.r[k] == v for k, v in keep.items()), 'registers'
    at = cur if g32(ctx + 8) < 0x3a000 else 0x3a000; return [g32(x) for x in range(at, g32(ctx + 8), 4)], g32(ctx + 8), bytes(s.ls[0x4000:0x38000])
if __name__ == '__main__':
    n = 0; show = {}
    for job in FN:
        s = make(job); r = random.Random(3)
        for o, w in zip((MOVE, HINT), OLD[job]): assert struct.unpack_from('>I', s.d, FN[job][1] + o)[0] == w, job
        for T in (1, 2, 4, 8, 16, 32, 100, 511):
            for tri in sorted({1, 2, T - 1, T, T + 1, 85, 86, 700, 3000} - {0}):
                for num in (8192, 11940, -1):
                    for mode in (0, 1, 2):
                        for room in (1, 0):
                            sd = r.randrange(1 << 30); a = go(s, tri, num, mode, sd, None, room); none = go(s, tri, -1, mode, sd, None, room); b = go(s, tri, num, mode, sd, T, room); assert b == (a if tri > T else none), (job, T, tri, num, mode); n += 1
                            if tri == 2 and num == 8192 and T == 8 and room: show[job, mode] = (a[0], b[0])
    print(n, 'cases right in 3 jobs: above T the same commands and the same memory, up to T the commands of a draw without a number')
    for k in sorted(show): print(k, 'before:', ' '.join('%x' % x for x in show[k][0]), '\n%30s after:' % '', ' '.join('%x' % x for x in show[k][1]))
    E = open('@BO3@/build/patch/zm_all10.elf', 'rb')
    for a, w, x in words(8): E.seek(a - 0x10000); assert struct.unpack('>I', E.read(4))[0] == w, hex(a); print('%x %08x -> %08x' % (a, w, x))
