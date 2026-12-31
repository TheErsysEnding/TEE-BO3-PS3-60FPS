"""pb2.py: second test bench of the agent post (after the first results, res/forms.json): what limits the full-screen passes of the post-processing?  Paused horde scene, version 19, parts fixp / cube off.
  python build/wf2/post/pb2.py SET[,SET] [rounds]     regs = 2 .. 48 declared registers for EVERY pass (game's programs), regsnew = the same with the new programs, strips = every pass drawn in
                                                      vertical strips (the same triangle through several scissors: the same picture), both = strips and registers together, diag = simpler programs in the
                                                      places (wrong pictures while measuring) that show what the reads cost
  python build/wf2/post/pb2.py list                   offline
Everything is put back at the end.  Table per pass, results in build/wf2/post/res/<sets>.json"""
import sys, struct, json, os; AR = sys.argv[1:]; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import pb, pbsets, cload; from pbsets import FX, CC, FZ, P, new; from fx import asm, words, text
F4, C1 = 0xc31dbe00, 0xc31dbc00; pbsets.LEN.update({F4: 112, C1: 32}); H = pb.H; AT = pb.AT; TAB = AT + 0x800
pb.SITES = pb.SITES + [0x3cdcf4]; pb.NAME = pb.NAME + ['depth copy (23)']
#        old word 1d60, width, height of the target, registers the program needs
SITE = [(0x2000400, 320, 360, 2), (0x2000400, 320, 180, 2), (0x2000400, 320, 180, 2), (0x8000440, 320, 180, 3), (0x2000400, 160, 90, 2), (0x2000400, 80, 45, 2), (0x2000400, 80, 45, 2), (0x2000400, 80, 45, 2), (0x8000440, 160, 90, 3), (0x2000400, 160, 90, 2), (0x2000400, 160, 90, 2), (0x8000400, 32, 1024, 8),
        (0x2000400, 960, 720, 2), (0x2000400, 960, 720, 2), (0x7000400, 960, 720, 7), (0x7000400, 960, 720, 7), (0x2000400, 1280, 1080, 2), (0x2000440, 960, 720, 2)]
def build(): b, y = cload.build([H + 'pb2.S', H + 'pb2.c'], AT, (), 'postpb2'); assert len(b) <= 0x800, len(b); return b, y
def par(y, width=0, regs=0, need=None):
    """the whole table: the same strips and registers for every pass; need = {pass: least number of registers}"""
    o = b''
    for i, (ct, w, h, k) in enumerate(SITE): r = max(regs, (need or {}).get(i, k)) if regs else 0; o += struct.pack('>5I', width if width < w else 0, ct & 0xffffff | r << 24 if r else 0, ct, w, h)
    return y['pb_par'], o
N3 = lambda: [P(FX, new('FX13')['FX13 new']), P(CC, new('CC8')['CC8 new']), P(FZ, new('FZ4')['FZ4 new'])]; ND = {14: 5, 15: 5}
def s_regs(y): return [('registers %d' % n, [par(y, 0, n)]) for n in (2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 48)]
def s_regsnew(y): return [('new, registers %d' % n, N3() + [par(y, 0, n, ND)]) for n in (5, 7, 8, 9, 10, 11, 12, 14, 16, 20, 24, 32)]
def s_strips(y): return [('strips %d' % w, [par(y, w, 0)]) for w in (32, 64, 96, 128, 192, 256, 320, 480)]
def s_both(y): return [('new, strips %d, registers %d' % (w, n), N3() + [par(y, w, n, ND)]) for w, n in ((64, 8), (128, 8), (256, 8), (480, 8), (64, 12), (128, 12), (256, 12), (64, 16), (128, 16), (128, 5))]
def s_diag(y):
    S = 'f[TEX0] tex2'; sc = 'TEX H0.xyz, %s\n' % S; cc = new('CC8')['CC8 new']; fx = new('FX13')['FX13 new']; q = par(y); four = ['TEX H0, f[TEX0] tex0', 'TEX H1, f[TEX0].zyzw tex0', 'TEX H0, f[TEX0].xwzw tex0', 'TEX H2, f[TEX0].zwzz tex0']
    C = [('1 TEX scene', 'TEX H0, ' + S), ('no TEX', 'MOV.X H0, {0.5}.x'), ('1 TEX glow (16F)', 'TEX H0, f[TEX0] tex0'), ('scene + glow', sc + 'TEX H1.xyz, f[TEX0] tex0\nMAD.X H0.xyz, H0, {4}.x, H1'), ('scene + cube at scene', sc + 'TEX H0, H0 tex1'), ('cube at a smooth place', 'TEX H0, f[TEX0] tex1'),
         ('CC8 without glow', cc.replace('TEX H1.xyz, f[TEX0] tex0', 'MOV.X H1.xyz, f[TEX0]')), ('CC8 without cube', cc.replace('TEX H0.xyz, H0 tex1', 'MOV.X H0.xyz, H0')), ('CC8 cube at one place', cc.replace('MAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y', 'MAD.X H0.xyz, H0, {0, 0.5}.x, {0, 0.5}.y')), ('CC8', cc)]
    R3, R2 = [x for x in fx.split('\n') if x.startswith('MAD R3')][0], [x for x in fx.split('\n') if x.startswith('MAD R2')][0]; z = lambda l: l[:l.index('{')] + '{0,0,0,0}' + l[l.index('}') + 1:]
    X = [('1 TEX', 'TEX H0, f[TEX1] tex0'), ('no TEX', 'MOV.X H0, {0.5}.x'), ('5 TEX', 'TEX H0, f[TEX1] tex0\nTEX H1, f[TEX0].zyxx tex0\nADD.X H0, H0, H1\nTEX H1, f[TEX0].xwxx tex0\nADD.X H0, H0, H1\nTEX H1, f[TEX0] tex0\nADD.X H0, H0, H1\nTEX H1, f[TEX0].zwzz tex0\nADD.X H0, H0, H1'),
         ('FX13 all 4 in the centre', fx.replace(R3, z(R3)).replace(R2, z(R2))), ('FX13 far reads in the centre', fx.replace(R2, z(R2))), ('FX13 near reads in the centre', fx.replace(R3, z(R3))), ('FX13', fx)]
    Z = [('1 TEX', 'TEX R0, f[TEX0] tex0'), ('no TEX', 'MOV R0, {0.5}.x')]
    Q = [('1 TEX', four[0]), ('no TEX', 'MOV.X H0, {0.5}.x'), ('4 TEX one place', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0] tex0\nADD.X H3, H0, H1\nTEX H0, f[TEX0] tex0\nADD.X H0, H3, H0\nTEX H2, f[TEX0] tex0\nADD_d4.X H0, H0, H2'), ('2 TEX left right', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0].zyzw tex0\nADD_d2.X H0, H0, H1'), ('2 TEX up down', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0].xwzw tex0\nADD_d2.X H0, H0, H1'),
         ('up down first', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0].xwzw tex0\nADD.X H3, H0, H1\nTEX H0, f[TEX0].zyzw tex0\nADD.X H0, H3, H0\nTEX H2, f[TEX0].zwzz tex0\nADD_d4.X H0, H0, H2')]
    O = [('no TEX', 'MOV.X H0, {0.5}.x')]; T = [('cc', CC, C), ('fx', FX, X), ('fz', FZ, Z), ('4-tap', F4, Q), ('copy', C1, O)]
    return [(' | '.join('%s: %s' % (n, l[i][0]) for n, a, l in T if i < len(l)), [P(a, l[i][1]) for n, a, l in T if i < len(l)] + [q]) for i in range(max(len(l) for _, _, l in T))]
SETS = {'regs': s_regs, 'regsnew': s_regsnew, 'strips': s_strips, 'both': s_both, 'diag': s_diag}
CODE = build()
def make(names):
    b, y = CODE; V = [v for s in names for v in SETS[s](y)]; T = {}
    for n, w in V:
        for a, d in w:
            if a == y['pb_par']: continue
            o = pbsets.orig(a, max(len(d), pbsets.LEN.get(a, 0)))
            if a not in T or len(T[a]) < len(o): T[a] = o
    return [('original', sorted(T.items()) + [par(y)])] + V
def blocks(V, P0):
    b, y = CODE; b = bytearray(b.ljust(0x800, b'\0')); struct.pack_into('>II', b, y['pb_tab'] - AT, TAB, P0); a, d = par(y); b[a - AT:a - AT + len(d)] = d; lists = []; data = b''; at0 = TAB + 4 * len(V); ln = [12 * len(w) + 4 for n, w in V]; dat = at0 + sum(ln); tab = []; pos = at0; seen = {}
    for (n, w), l in zip(V, ln):
        tab.append(pos); pos += l; q = b''
        for a, d in w:
            assert len(d) % 4 == 0 and a % 4 == 0
            if d not in seen: seen[d] = dat + len(data); data += d
            q += struct.pack('>3I', a, len(d) // 4, seen[d])
        lists.append(q + bytes(4))
    o = bytes(b) + struct.pack('>%dI' % len(V), *tab) + b''.join(lists) + data; assert len(o) < 0x20000, len(o); return o, y
pb.blocks = blocks
if __name__ == '__main__':
    if AR[0] == 'list':
        for s in SETS:
            V = make([s]); o, y = blocks(V, 7744); print('set %s: %d variants, %d bytes to load, code %d bytes' % (s, len(V), len(o), len(CODE[0])))
            for n, w in V: print('   ', n, ['%x:%d' % (a, len(d)) for a, d in w]); [None for a, d in w if a >= 0xc0000000 and text(d)]
        sys.exit()
    names = AR[0].split(','); RN = int(AR[1]) if len(AR) > 1 else 3; V = make(names); K = [n for n, _ in V]; B = pb.Bench(); D = {k: [] for k in K}
    try:
        for x in (F4, C1): a = B.send(B.f, 'r32 %x 4' % x, 8, 1); assert pbsets.orig(x, 16).hex(' ', 4) in a, 'other program at %x: %s' % (x, a)
        B.go(V)
        for r in range(RN):
            N = list(range(len(V))) if r % 2 == 0 else list(range(len(V)))[::-1]; N = [0] + N if r else N
            for i, x in zip(N, B.measure(N)): D[K[i]].append(x)
        res = {}; J = [i for i in range(17) if i not in (13, 15)]; print('%-46s' % 'ms per pass' + ' '.join('%6s' % pb.NAME[i].split()[0] for i in J) + '     23     45')
        for k in K:
            S = {q: [v for _, s in D[k] for v in s.get(q, [])] for q in (23, 45)}; row = pb.rows(D[k]); row[14] = row.get(14) or row.get(15); res[k] = {'passes': row, 'steps': {q: pb.med(v) for q, v in S.items()}, 'raw': [{i: r[i][1] - r[i][0] for i in r} for r, _ in D[k]], 'rawsteps': S}
            print('%-46s' % k[:46] + ' '.join('%6.4f' % row[i][0] if row.get(i) else '   -  ' for i in J) + ' %6.4f %6.4f' % (res[k]['steps'][23], res[k]['steps'][45]))
        os.makedirs(H + 'res', exist_ok=True); json.dump(res, open(H + 'res/%s.json' % ('_'.join(names)), 'w', newline='\n'))
    finally: B.close()
