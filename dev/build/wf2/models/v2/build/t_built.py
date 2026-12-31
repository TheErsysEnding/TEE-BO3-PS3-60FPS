"""t_built.py: late.S as it stands in the built program x.elf (integ.py): the state rule over made-up pictures, and the two jumps run from the game's own functions"""
import sys, random, json; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
J = json.load(open('x.json'))['j']; s = {k: int(v, 16) for k, v in J['sym'].items() if not k.startswith('L')}; W = int(J['work'], 16); U = 0xffffffff; BL = (0x1997400, 0x1a8ac80); bad = N = off = 0
m = ppcrun.Machine('@BO3@/build/wf2/models/v2/build/x.elf', snap='@BO3@/logs/snap/r20c', text=False); m.quiet(); POOL = {b: m.r32(b + 0xca508) for b in BL}; print({k: hex(v) for k, v in s.items()}, hex(W), [m.r32(s['late_set'] + 4 * i) for i in range(4)], '%08x %08x' % (m.r32(0x3c60a8), m.r32(0x3e5448)))
random.seed(9); st = [0] * 4; g = f = 100; t = 1000; lim = [240000, 40000, 16]; m.write(W, bytes(16)); m.w32(0xe0b8e4, g); m.w32(0xe0b8e8, f); m.option('tbstep', 0)
for i in range(1500):
    if i == 700: lim = [80000, 20000, 3]; [m.w32(s['late_set'] + 4 * j, v) for j, v in enumerate(lim)]
    g = g + 1 & U; m.w32(0xe0b8e4, g); left = random.choice([lim[0], lim[0] - 1, lim[1], lim[1] - 1, 0, 700000, 700000]) if random.random() < .2 else lim[0] + random.randrange(500000); t = t + random.randrange(1, 1400000) & U
    if random.random() > .03: f = g; m.w32(0xe0b8e8, f); m.w32(W, t); st[0] = t
    m.option('tb', t + left & U); b = BL[i & 1]; nl = POOL[b] + 0x36f000; m.w32(0x1947d00, b); m.write(nl, bytes(range(1, 129))); m.w32(nl + 0x88, 0x77); was = st[3]; m.call(s['late_note'])
    x = (t + left - st[0] & U) if g == f else 0; st[1] = x
    if st[3]: st[3] = 8 if x >= lim[1] else 0
    else:
        st[2] = st[2] + 1 if x >= lim[0] else 0
        if st[2] >= lim[2]: st[2], st[3] = 0, 8
    off += st[3] > 0; N += 1; ok = [m.r32(W + 4 * j) for j in range(4)] == st and m.r32(nl + 0x88) == st[3] and m.read(nl, 128) == (bytes(128) if was else bytes(range(1, 129))); bad += not ok
    if not ok and bad < 4: print('WRONG', i, st, [m.r32(W + 4 * j) for j in range(4)])
print('pictures', N, 'lists off', off, 'wrong', bad)
