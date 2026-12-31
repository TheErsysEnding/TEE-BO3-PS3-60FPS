"""t_late.py [elf]: late.S in the interpreter over the recordings r20c and fire.
1. late_note and late_fin one behind the other, thousands of pictures with made-up times and limits, against the same rule written down again in python
2. the game's own functions 3c6024 (beginning of a picture in the drawing thread) and 3e5410 (the chip's interrupt) with and without our jumps: nothing else may change"""
import sys, random; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun, struct
ELF = sys.argv[1] if len(sys.argv) > 1 else ppcrun.BASE; W = 0x2c9e680; AT = 0xdcf000; BL = (0x1997400, 0x1a8ac80); bad = N = 0; seen = {}; U = 0xffffffff
for snap in ('r20c', 'fire'):
    m = ppcrun.Machine(ELF, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.hook(0x9083d0, ret=0)          # 9083d0 only tells the chip how far the commands are written (its register is not in the recording)
    m.map(0x3a00000, 0x1000); m.hook(0xa3a094, ret=0x3a00000); POOL = {b: m.r32(b + 0xca508) for b in BL}; m.write(W, bytes(16)); m.keep(); C = [(g, f, o, b) for g, f in ((100, 100), (100, 99), (0, U), (None, None)) for o in (0, 8) for b in BL]; R = {}
    for new in (0, 1):
        m.reset()
        if new:
            s = m.loadcode(['@BO3@/build/wf2/models/v2/late/late.S'], AT, defs=['LATEW=%#x' % W]); assert m.r32(0x3c60a8) == 0x7c2004ac and m.r32(0x3e5448) == 0x93e4b8e8
            for a, n in ((0x3c60a8, 'late_note'), (0x3e5448, 'late_fin')): m.w32(a, 0x48000001 | (s[n] - a & 0x3fffffc))
            m.keep()
        for c in C:                                                                        # part 2, whole functions
            m.reset(); g, f, o, b = c; m.option('tb', 5000000); m.option('tbstep', 1000)
            if g is not None: m.w32(0xe0b8e4, g); m.w32(0xe0b8e8, f)
            m.w32(W + 12, o); m.w32(POOL[b] + 0x36f088, 0x55); nl = POOL[b] + 0x36f000; m.write(nl, bytes(range(1, 129))); r = m.call(0x3c6024, b); x = m.changed(); R[new, 'begin', c] = r.r3, [y for y in x if not (W <= y[0] < W + 16 or nl <= y[0] < nl + 0x80 or nl + 0x88 <= y[0] < nl + 0x8c)], m.r32(nl + 0x88), r.n, m.read(nl, 128) == (bytes(128) if new and o else bytes(range(1, 129)))
            for cause in (0x00020000, 0x00010005):
                m.reset(); m.w32(0xe0b8e8, f or 7); m.option('tb', 6000000); m.option('tbstep', 1000); r = m.call(0x3e5410, cause); x = m.changed(); R[new, 'fin', c, cause] = 0, [y for y in x if not W <= y[0] < W + 4], m.r32(W), r.n, m.r32(0xe0b8e8)
    for k in [k for k in R if k[0] == 0]:
        a, b = R[k], R[(1,) + k[1:]]; ok = a[:2] == b[:2] and a[4:] == b[4:] and (k[1] == 'fin' or a[4] is True); N += 1
        ok = ok and (b[2] in (0, 8) and a[2] == 0x55 if k[1] == 'begin' else b[2] in (6000000, 6001000, 6002000, 6003000) and a[2] == 0); bad += not ok; seen[snap, k[1]] = 'instructions %d -> %d' % (a[3], b[3])
        if not ok and bad < 4: print('WRONG', snap, k, [x[2:] for x in (a, b)], a[1][:4], b[1][:4])
    random.seed(5); st = [0, 0, 0, 0]; g = f = 100; t = 1000; lim = [240000, 40000, 16]; sw = off = 0                 # part 1
    m.reset(); m.write(W, bytes(16)); m.w32(0xe0b8e4, g); m.w32(0xe0b8e8, f); m.option('tbstep', 0)
    for i in range(3000):
        if i % 250 == 0:
            lim = random.choice([[240000, 40000, 16], [240000, 40000, 16], [100, 50, 1], [U, 40000, 16], [0, 0, 1], [240000, 40000, 3], [0x80000000, 0x7fffffff, 2]]); [m.w32(s['late_set'] + 4 * j, v) for j, v in enumerate(lim)]; calm = random.choice([0.02, 0.1, 0.5])
            if random.random() < .3: g = f = U - 3; m.w32(0xe0b8e4, g); m.w32(0xe0b8e8, f)
        g = g + 1 & U; m.w32(0xe0b8e4, g)                                                 # the drawing thread gives the picture away
        rest = random.choice([240000, 239999, 40000, 39999, 0, 1, 1 << 31, 300000]) if random.random() < calm else random.randrange(200000, 900000); late = random.random() < calm / 5
        t = t + random.randrange(1, 1500000) & U
        if not late or f != g - 1 & U:
            m.option('tb', t | random.getrandbits(8) << 32); m.call('late_fin', 247, 0xe10000, regs={'r31': f + 1 & U}) if 0 else None
            f = g; m.w32(0xe0b8e8, f); m.w32(W, t); st[0] = t
        now = t + rest & U; m.option('tb', now | random.getrandbits(8) << 32); b = random.choice(BL); no = random.random() < .03
        m.w32(0x1947d00, b); m.w32(b + 0xca508, 0 if no else POOL[b]); m.w32(POOL[b] + 0x36f088, 0x77); nl = POOL[b] + 0x36f000; m.write(nl, bytes(range(1, 129))); was = st[3]; m.call('late_note')
        left = (now - st[0] & U) if g == f else 0; st[1] = left
        if st[3]: st[3] = 8 if left >= lim[1] else 0
        else:
            st[2] = st[2] + 1 if left >= lim[0] else 0
            if st[2] >= lim[2]: st[2], st[3] = 0, 8
        off += st[3] > 0; N += 1; got = [m.r32(W + 4 * j) for j in range(4)]; fl = m.r32(POOL[b] + 0x36f088); ok = got == st and fl == (0x77 if no else st[3]) and m.read(nl, 128) == (bytes(128) if was and not no else bytes(range(1, 129))); bad += not ok; sw += 1
        if not ok and bad < 4: print('WRONG', snap, i, lim, 'got', got, 'want', st, hex(fl), no); print(was, no, '%x' % nl, m.read(nl, 128).hex())
    print(snap, seen[snap, 'begin'], '| interrupt', seen[snap, 'fin'], '| made-up pictures', sw, 'of them with lists off', off); del m
print('cases', N, 'wrong', bad)
