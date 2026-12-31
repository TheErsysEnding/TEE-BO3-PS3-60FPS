"""tmut.py snap client|server number seed: like trand.py, but before every ray one or more figures are CHANGED after the table has learned them (hidden bones, models switched off, another model of the same size, another bone it hangs on, other list of
duplicates, poses that must be calculated again, another map, active foot placement). Old and new program see the same changed memory; the answers must be equal"""
import sys, random; A0 = sys.argv[1:]; sys.argv = [sys.argv[0], A0[0], A0[1], '0', A0[3], 'fig']
exec(open('@BO3@/build/wf1/r2_rays/trand.py', encoding='utf8').read().split('stk = lim')[0])
import collections; N = int(A0[2]); f0 = S['fig:fg_test']; OBJ = {}
def h0(mm): OBJ[mm.regs.r[3] & 0xffffffff] = 1; return 'original'
m.hook(f0, py=h0, args=0)
for i in range(150): one(*ray(), 1); m.reset()
m.unhook(f0); OBJ = sorted(OBJ); info = {}
for o in OBJ: n = m.read(o + 154, 1)[0]; ml = m.r32(o + 8); info[o] = (n, ml, m.r32(ml, n) if n > 1 else (m.r32(ml),), m.r32(o + 152) >> 16, m.r32(o + 128))
size = collections.defaultdict(list)                                         # models of the pool with the same number of bones
for a in range(0x12c71f0, 0x13218f8 + 1, 196):
    w = m.r32(a, 48)
    if w[0] > 0x30000000 and m.mapped(w[0], 64) and w[22] and m.mapped(w[22], 44): size[m.read(a + 188, 1)[0]].append(a)
OFF0 = {o: m.r32(o + 132) for o in OBJ}
def hide(o): b = rnd.randrange(info[o][3]); a = o + 12 + 4 * (b >> 5); m.w32(a, m.r32(a) | 0x80000000 >> (b & 31))
def off(o): m.w32(o + 132, m.r32(o + 132) ^ 1 << rnd.randrange(info[o][0]))
def model(o): i = rnd.randrange(info[o][0]); x = info[o][2][i]; c = [y for y in size[m.read(x + 188, 1)[0]] if y != x]; c and m.w32(info[o][1] + 4 * i, rnd.choice(c))
def dup(o): c = [p for p in OBJ if info[p][3] == info[o][3] and info[p][0] == info[o][0] and info[p][4] >> 16 != info[o][4] >> 16]; c and m.write(o + 128, m.read(rnd.choice(c) + 128, 2))
def pose(o): m.write(o + 96, bytes(28))                                      # calculated bones and stamp
def maps(o): c = m.r32(0xe138d0); m.w32(c + 84, m.r32(c + 84) - rnd.randrange(1, 9))
def two(o): model(o); off(o)
def move(o): sk = m.r32(o + 44); n = info[o][3]; sk and [m.wf(sk + 32 * b + 16, *[x + rnd.uniform(-3, 3) for x in m.rf(sk + 32 * b + 16, 3)]) for b in rnd.sample(range(n), min(n, 5))]
MUT = [hide, off, model, dup, pose, maps, two, move]; cnt = collections.Counter(); bad = lim = stk = hit = 0; c0 = m.r32(K[0][1] + 32, 12); t0 = time.time(); same_way = 0
for i in range(N):
    s, e, mk = ray(); f = rnd.choice(MUT); os_ = rnd.sample(OBJ, min(len(OBJ), rnd.choice((1, 3, 8, len(OBJ))))); st = rnd.getstate()
    def change(mm):                                                            # inside of a handler, so that reset() takes it back
        rnd.setstate(st)
        for o in (os_[:1] if f is maps else os_): f(o)
        return 'original'
    m.hook(FN, py=change, args=0); x = one(s, e, mk, 0); a = out(x); m.reset(); x = one(s, e, mk, 1); b = out(x); m.reset(); m.unhook(FN); cnt[f.__name__] += 1; lim += a[0] != 'ret'; hit += struct.unpack_from('>H', a[2], 40)[0] in {t[0] for t in T}
    if a != b and a[:3] == b[:3]:
        dw = {q & ~3 for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)}; rd = lambda M, q: int.from_bytes(bytes(M.get(q + i, m.read(q + i, 1)[0]) for i in range(4)), 'big')
        if all(rd(a[3], q) >> 21 == rd(b[3], q) >> 21 == 0xd0000000 >> 21 for q in dw): b = a; stk += 1
    if a != b and not a[0] == b[0] != 'ret':
        bad += 1
        if bad < 8: d = sorted(q for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)); print('DIFFERENT', i, f.__name__, ['%x' % o for o in os_[:4]], a[:2], b[:2], 'answer same' if a[2] == b[2] else (a[2].hex(' ', 4), b[2].hex(' ', 4)), ranges(d)[:6])
assert all(m.r32(o + 132) == q for o, q in OFF0.items()), 'the start state was changed'; print('%s %s: %d objects, %d rays %s, %d hit a figure, %d DIFFERENT, %d did not end in both, %d only stack addresses; %.0f s' % (snap, side, len(OBJ), N, dict(cnt), hit, bad, lim, stk, time.time() - t0)); m.close()
