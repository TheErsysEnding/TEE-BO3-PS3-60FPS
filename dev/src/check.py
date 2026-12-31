"""Independent check of a patched ELF against the original. usage: check.py orig patched info.json"""
import sys, struct, json
from elfppc import Elf
a, b, inf = Elf(sys.argv[1]), Elf(sys.argv[2]), json.load(open(sys.argv[3])); cfg = json.load(open(sys.argv[4]))
A, B = a.f, b.f; assert len(A) == len(B)
S, main = inf['sym'], int(cfg['main'], 16); cave, end = inf['cave'], inf['cave'] + inf['len']
PT = {int(q[0], 16): int(q[2], 16) for q in cfg.get('patches', [])}
HK = {int(h['at'], 16): (k, int(h['old'], 16), int(h['ret'], 16)) for k, h in cfg.get('hooks', {}).items()}
CB = {int(v, 16): k for k, v in cfg.get('cb', {}).items()}; seen = set()
GP = {int(q[0], 16): i for i, q in enumerate(cfg.get('gpu', []))}; gseen = set()
SX = {int(q[0], 16): (k, q[1], q[2]) for k, q in enumerate(cfg.get('switch', []))}
def w(x): return struct.unpack_from('>I', B, b.o(x))[0]
def tgt(x):
    i = w(x); assert i >> 26 == 18 and not i & 2, hex(x); return Elf._t(x, i), i & 1
def imm(x, r):
    h, l = w(x), w(x+4); assert h >> 16 == (15 << 10 | r << 5) and l >> 16 == (24 << 10 | r << 5 | r), hex(x); return (h & 0xffff) << 16 | l & 0xffff
diff = [i for i in range(0, len(A), 4) if A[i:i+4] != B[i:i+4]]
co = b.o(cave); outside = [i for i in diff if not co <= i < co + inf['len'] and i >= 0x200]
hdr = [i for i in diff if i < 0x200]
sites = {}
for i in outside:
    x = i - a.ph[0][2] + a.ph[0][3]
    if x in PT: assert w(x) == PT[x]; print('patch at %#x: ok' % x); continue
    if x in HK:
        k, o, _ = HK.pop(x); assert a.u(x) == o and tgt(x) == (S['stub_' + k], 0); print('switchable patch at %#x -> %s: ok' % (x, k)); continue
    if x in SX:                                           # switch: exact words of the stub, original behaviour while its word is 0
        k, kd, nm = SX.pop(x); t, lk = tgt(x); W = int(inf['switches'][nm], 16); o = a.u(x); assert t == S['sw_%d' % k] and W >= b.ph[1][3] + a.ph[1][6] and W + 8 <= b.ph[1][3] + b.ph[1][6]
        if kd == 'li':
            X = o >> 21 & 31; h = W + 0x8000 >> 16; l = W - (h << 16) & 0xffff; assert o >> 16 == 14 << 10 | X << 5 and X and not lk and not l & 3
            assert [w(t + 4*i) for i in range(3)] == [15 << 26 | X << 21 | h, 58 << 26 | X << 21 | X << 16 | l | 2, 14 << 26 | X << 21 | X << 16 | o & 0xffff] and tgt(t + 12) == (x + 4, 0), hex(x)
        else:
            assert lk == 1 and o >> 26 == 18 and imm(t, 12) == W and [w(t + 4*i) for i in (2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16)] == [0x816c0000, 0x2f8b0000, 0x409e0008, 0x816c0004, 0x396b0001, 0x800c0000, 0x7f8b0040, 0x419c0010, 0x39600000, 0x916c0004, 0x916c0004, 0x38600000, 0x4e800020], [hex(w(t + 4*i)) for i in range(17)]
            assert tgt(t + 20) == tgt(t + 52) == (a.target(x), 0), hex(x)
        print('switch at %#x (%s, word %#x): ok' % (x, nm, W)); continue
    old = a.target(x); new, lk = tgt(x); ind = old is None; assert lk == 1 and (not ind or a.u(x) & 0xfc0007ff == 0x4c000421), hex(x)
    if ind: old = 0                                       # bctrl: the stub takes the target from ctr
    if new == S['hook_main']: assert old == main; print('hook at %#x replaces call of main %#x: ok' % (x, old)); continue
    if x in CB and new == S['cb_' + CB[x]]: seen.add(x); continue
    if x in GP:                                           # drawing step: plugin before, the original function, plugin after
        i = GP[x]; assert new == S['gpu_%d' % i]; e1 = S.get('gpu_%d' % (i + 1), S['gpu_end'])
        J = [tgt(y) for y in range(new, e1, 4) if w(y) >> 26 == 18]; assert len(J) == 4 and J[0] == (S['gpu_b'], 1) and J[2:] == [(old, 1), (S['gpu_e'], 1)] and new < J[1][0] < e1 and not J[1][1], hex(x); gseen.add(x); continue
    k = (new - S['entries']) // 24; assert (new - S['entries']) % 24 == 0 and 0 <= k < inf['sites']
    r = imm(new, 11); goal = imm(new + 8, 12) if not ind else 0; assert not ind or (w(new + 8), w(new + 12)) == (0x7d8902a6, 0x60000000), hex(x); assert r == inf['recs'] + 64*k and (goal == old or x in CB and goal == S['cb_' + CB[x]]), hex(x); seen |= {x} & set(CB); assert tgt(new + 16) == (S['enter'], 0)
    ex = S['exits'] + 16*k; assert imm(ex, 11) == r and tgt(ex + 8) == (S['leave'], 0)
    t = S['table'] + 16*k; assert w(t) == x and w(t+4) == old and b.cs(w(t+12)) is not None
    sites[x] = k
assert not HK, HK
assert gseen == set(GP) and not SX, (gseen, SX)
if GP: print('drawing steps ok:', len(gseen))
if CB:
    assert seen == set(CB), seen; order = [S[k] for k in ('cb_pad', 'cb_info', 'cb_main', 'cb_srv', 'cb_end')]
    for i, k in enumerate(('pad', 'info', 'main', 'srv')):
        site = next(x for x, n in CB.items() if n == k); out = [tgt(x) for x in range(order[i], order[i+1], 4) if w(x) >> 26 == 18]
        assert out == [(a.target(site), 1 if i < 2 else 0)], (k, out)
    print('plugin places ok:', {n: hex(x) for x, n in CB.items()}, '| words at', hex(inf['cbw'])); assert inf['cbw'] + 64 <= b.ph[1][3] + b.ph[1][6]
if 'stub_wait' in S:
    R = {int(h['ret'], 16) for h in cfg['hooks'].values()}; out = [tgt(x)[0] for x in range(S['stub_wait'], S['stub_end'], 4) if w(x) >> 26 == 18]
    assert set(out) == R and w(S['stub_end'] - 4) >> 26 == 18; print('patch code returns only to', [hex(t) for t in sorted(R)], '| switch words at', hex(inf['sw']))
    q = b.ph[1]; assert inf['sw'] >= a.ph[1][3] + a.ph[1][6] and inf['sw'] + 64 <= q[3] + q[6]
assert len(sites) == inf['sites'] == len(set(sites.values()))
br = [(x, tgt(x)[0]) for x in range(S['hook_main'], S['enter'], 4) if w(x) >> 26 == 18 and not w(x) & 2]
back = [t for x, t in br if not cave <= t < end]; assert back == [main], [hex(t) for t in back]
print('timed calls ok:', len(sites), '| jump back to main ok | changed header words at', [hex(i) for i in hdr], '| nothing else differs')
for i in (0, 1): print('segment', i, [hex(x) for x in a.ph[i][3:7]], '->', [hex(x) for x in b.ph[i][3:7]])
