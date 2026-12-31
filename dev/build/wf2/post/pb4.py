"""pb4.py: fourth test bench of the agent post: why does the pass 5 (4-tap, 320x180 -> 160x90, only 14400 pixels) take 0.136 ms, about 0.1 ms more than its pixels and bytes need?  Paused horde scene, version 19, parts off.
  python build/wf2/post/pb4.py SET[,SET] [rounds]     small = other places in memory for target and source, half picture, drawn twice, other format, wait before; put back at the end; wrong glow while measuring
  python build/wf2/post/pb4.py list                   offline
Table per pass, results in build/wf2/post/res/<sets>.json"""
import sys, struct, json, os; AR = sys.argv[1:]; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import pb, pbsets, cload; from pbsets import P; from fx import asm, words, text
H = pb.H; AT = pb.AT; TAB = AT + 0x800; SCR = AT + 0x6000; F4 = 0xc31dbe00; pbsets.LEN.update({F4: 112})
pb.SITES = pb.SITES + [0x3cdcf4]; pb.NAME = pb.NAME + ['depth copy (23)']
def build(): b, y = cload.build([H + 'pb4.S', H + 'pb4.c'], AT, (), 'postpb4'); assert len(b) <= 0x800, len(b); return b, y
CODE = build(); Y = CODE[1]; W = lambda *a: struct.pack('>%dI' % len(a), *a); M1 = lambda m, *v: [len(v) << 18 | m] + list(v)
def site(i, before=(), after=(), reps=1):
    """patches for one pass: commands before, behind, number of draws"""
    b, a = list(before), list(after); assert len(b) <= 24 and len(a) <= 24; o = []
    if b: o.append((SCR + 256 * i, W(*b)))
    if a: o.append((SCR + 256 * i + 128, W(*a)))
    return o + [(Y['pb_par'] + 20 * i, W(SCR + 256 * i, len(b), SCR + 256 * i + 128, len(a), reps))]
NONE = [(Y['pb_par'] + 20 * i, bytes(20)) for i in range(18)]
def s_small():
    S = 0x598000; T = 0x610000; sc = lambda w, h: M1(0x8c0, w << 16, h << 16); L = [('pass 5 drawn twice', site(4, reps=2)), ('pass 5 three times', site(4, reps=3)), ('pass 5 upper half', site(4, sc(160, 45), sc(160, 90))), ('pass 5 left half', site(4, sc(80, 90), sc(160, 90))), ('pass 5 only 16x16', site(4, sc(16, 16), sc(160, 90)))]
    for t in (0x64c000, 0x688000, 0x520000, 0x55c000, T + 0xa00 * 8, T + 0xa00 * 16, T + 0xa00 * 32, T + 0xa00 * 64): L.append(('pass 5 target %x' % t, site(4, M1(0x210, t), M1(0x210, T))))
    for s in (0x520000, S + 0xa00 * 8, S + 0xa00 * 16, S + 0xa00 * 32, S + 0xa00 * 64): L.append(('pass 5 source %x' % s, site(4, M1(0x1a00, s), M1(0x1a00, S))))
    L += [('pass 5 target 8 bit', site(4, M1(0x208, 0x06070148), M1(0x208, 0x0607014b))), ('pass 5 source nearest', site(4, M1(0x1a14, 0x01014000), M1(0x1a14, 0x02024000))), ('pass 5 wait before', site(4, M1(0x110, 0))), ('pass 4 wait behind', site(3, (), M1(0x110, 0))), ('pass 5 texture cache cleared', site(4, M1(0x1fd8, 1) + M1(0x1fd8, 2)))]
    L += [('pass 5 source 8 bit', site(4, M1(0x1a00, 0x520000, 0x1a529), M1(0x1a00, S, 0x1fa29))), ('pass 5 source 16F bigger pitch', site(4, M1(0x1840, 0x101400), M1(0x1840, 0x100a00)))]
    L += [('pass 4 target 520000+', site(3, M1(0x210, 0x55c000), M1(0x210, S))), ('pass 4 drawn twice', site(3, reps=2)), ('pass 6 drawn twice', site(5, reps=2)), ('pass 1 drawn twice', site(0, reps=2)), ('pass 1 upper half', site(0, sc(320, 180), sc(320, 360)))]
    tiny = 0x00040004; full = 0x03c002d0; both = lambda b, a: site(14, b, a) + site(15, b, a)          # how much of the big passes is memory?  a picture of 4 x 4 texels needs none; main memory (any content, only read) instead of the chip's memory
    L += [('15 output, tiny source', site(16, M1(0x1a18, tiny), M1(0x1a18, full))), ('15 output, source in main memory', site(16, M1(0x1a00, 0x1000000, 0x1a52a), M1(0x1a00, 0xf80000, 0x1a529))), ('14 edge smoothing, tiny source', both(M1(0x1a18, tiny), M1(0x1a18, full))), ('13 colour, tiny scene', site(12, M1(0x1a58, tiny), M1(0x1a58, full))), ('13 colour, tiny scene and glow', site(12, M1(0x1a58, tiny) + M1(0x1a18, tiny), M1(0x1a58, full) + M1(0x1a18, 0x00a0005a))), ('1 copy, tiny source', site(0, M1(0x1a18, tiny), M1(0x1a18, full)))]
    return L
SC = lambda x: 'MUL R1, f[TEX0], {%r}.x\nTEX H0.x, R1 tex0\nTEX H0.y, R1.zyzw tex0\nTEX H0.z, R1.xwzw tex0\nTEX H0.w, R1.zwzz tex0' % x        # source texels between two pixels: 2 * x
def s_reads():
    import forms13; C = forms13.CC8; assert C.count(' tex2') == 1 and C.count(' tex0') == 1 and C.count('H0 tex1') == 1        # unit 0 = glow 160x90 16F (64c000), unit 1 = colour cube, unit 2 = scene 8 bit (f80000).  What do the picture reads of the colour correction cost?
    n = C.replace(' tex0', ' tex2'); q = C.replace('H0 tex1', 'H0 tex2'); G = [l for l in C.split('\n') if l.endswith(' tex0')]; assert len(G) == 1 and 'H1.xyz' in G[0]; two = C.replace(G[0], G[0].replace('H1.xyz', 'H1.xy') + '\n' + G[0].replace('H1.xyz', 'H1.z'))
    ma = [l for l in C.split('\n') if l.startswith('MAD.X H0.xyz, H0, {4}.x, H1')]; assert len(ma) == 1; hl = C.replace(ma[0], ma[0] + '\n' + G[0] + '\nMAD.X H0.xyz, H1, {0.00390625}.x, H0'); X = lambda r, new, old: site(12, M1(r, new), M1(r, old)); F = lambda f: X(0x1a04, f, 0x1ba29)
    cc = [('13: our program', C), ('13: glow read from the 8 bit picture', n), ('13: cube read as a flat picture', q), ('13: both', q.replace(' tex0', ' tex2')), ('13: without glow', forms13.CN8)]
    extra = [('13: glow 16F, nearest', C, X(0x1a14, 0x01014000, 0x02024000)), ('13: glow as 8 bit (one read)', C, F(0x1a529)), ('13: glow as Y16X16 (one read)', C, F(0x1b529)), ('13: glow as Y16X16, two reads', two, F(0x1b529)), ('13: glow as 8 bit, high + low', hl, F(0x1a529)), ('13: cube nearest', C, X(0x1a34, 0x01014000, 0x02024000)), ('13: scene without sRGB', C, X(0x1a48, 0x10010303, 0x10710303))]
    cx = [(a, [P(pbsets.CC, t)] + w) for a, t, w in extra]
    return [(a, [P(pbsets.CC, t)]) for a, t in cc] + cx + [('pass 5, 6: 4 TEX, %s texel between two pixels' % n, [P(F4, SC(x))]) for n, x in (('2', 1.0), ('1', .5), ('1/2', .25), ('0', 0.0), ('4', 2.0))] + [('pass 5, 6: ' + n, [P(F4, t)]) for n, t in (('1 TEX', 'TEX H0, f[TEX0] tex0'), ('no TEX', 'MOV.X H0, {0.5}.x'), ('4 TEX one place', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0] tex0\nADD.X H3, H0, H1\nTEX H0, f[TEX0] tex0\nADD.X H0, H3, H0\nTEX H2, f[TEX0] tex0\nADD_d4.X H0, H0, H2'),
    ('left right', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0].zyzw tex0\nADD_d2.X H0, H0, H1'), ('up down', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0].xwzw tex0\nADD_d2.X H0, H0, H1'), ('up down first', 'TEX H0, f[TEX0] tex0\nTEX H1, f[TEX0].xwzw tex0\nADD.X H3, H0, H1\nTEX H0, f[TEX0].zyzw tex0\nADD.X H0, H3, H0\nTEX H2, f[TEX0].zwzz tex0\nADD_d4.X H0, H0, H2'))]
SETS = {'small': s_small, 'reads': s_reads}
def make(names):
    V = [v for s in names for v in SETS[s]()]; T = {}
    for n, w in V:
        for a, d in w:
            if a < 0xc0000000: continue
            o = pbsets.orig(a, max(len(d), pbsets.LEN.get(a, 0)))
            if a not in T or len(T[a]) < len(o): T[a] = o
    return [('original', sorted(T.items()) + NONE)] + V
def blocks(V, P0):
    b, y = CODE; b = bytearray(b.ljust(0x800, b'\0')); struct.pack_into('>II', b, y['pb_tab'] - AT, TAB, P0); lists = []; data = b''; at0 = TAB + 4 * len(V); ln = [12 * len(w) + 4 for n, w in V]; dat = at0 + sum(ln); tab = []; pos = at0; seen = {}
    for (n, w), l in zip(V, ln):
        tab.append(pos); pos += l; q = b''
        for a, d in w:
            assert len(d) % 4 == 0 and a % 4 == 0
            if d not in seen: seen[d] = dat + len(data); data += d
            q += struct.pack('>3I', a, len(d) // 4, seen[d])
        lists.append(q + bytes(4))
    o = bytes(b) + struct.pack('>%dI' % len(V), *tab) + b''.join(lists) + data; assert len(o) < 0x6000, len(o); return o, y
pb.blocks = blocks
if __name__ == '__main__':
    if AR[0] == 'list':
        for s in SETS:
            V = make([s]); o, y = blocks(V, 7744); print('set %s: %d variants, %d bytes to load, code %d bytes' % (s, len(V), len(o), len(CODE[0])))
            for n, w in V: print('   ', n, ['%x:%s' % (a, d.hex() if len(d) < 40 else len(d)) for a, d in w if n != 'original'])
        sys.exit()
    names = AR[0].split(','); RN = int(AR[1]) if len(AR) > 1 else 3; V = make(names); K = [n for n, _ in V]; B = pb.Bench(); D = {k: [] for k in K}
    try:
        a = B.send(B.f, 'r32 %x 4' % F4, 8, 1); assert pbsets.orig(F4, 16).hex(' ', 4) in a, 'other program: ' + a
        B.go(V)
        for r in range(RN):
            N = list(range(len(V))) if r % 2 == 0 else list(range(len(V)))[::-1]; N = [0] + N if r else N
            for i, x in zip(N, B.measure(N)): D[K[i]].append(x)
        res = {}; J = [i for i in range(17) if i not in (13, 15)]; print('%-34s' % 'ms per pass' + ' '.join('%6s' % pb.NAME[i].split()[0] for i in J) + '     23     45')
        for k in K:
            S = {q: [v for _, s in D[k] for v in s.get(q, [])] for q in (23, 45)}; row = pb.rows(D[k]); row[14] = row.get(14) or row.get(15); res[k] = {'passes': row, 'steps': {q: pb.med(v) for q, v in S.items()}, 'raw': [{i: r[i][1] - r[i][0] for i in r} for r, _ in D[k]], 'rawsteps': S}
            print('%-34s' % k[:34] + ' '.join('%6.4f' % row[i][0] if row.get(i) else '   -  ' for i in J) + ' %6.4f %6.4f' % (res[k]['steps'][23], res[k]['steps'][45]))
        os.makedirs(H + 'res', exist_ok=True); json.dump(res, open(H + 'res/%s.json' % ('_'.join(names)), 'w', newline='\n'))
    finally: B.close()
