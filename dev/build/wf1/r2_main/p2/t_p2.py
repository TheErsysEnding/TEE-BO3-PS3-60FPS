"""tests of ev3.S and med.S: med against the old function (random histories, all lengths, special numbers), ev3 against a model of the queue"""
import sys, random, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
CFG = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/wf1/r2_main/p2/live_b.json'
B, V = build(CFG); nm = {k: v for p in ('r2_ev3', 'r2_med') for k, v in base.SYM[p].items()}; rnd = random.Random(3); m = mach('fire', 'main', B, []); M32 = 0xffffffff; tot = 0
def ok(c, *t):
    global tot
    if not c: tot += 1; print('WRONG', *t) if tot < 20 else None
P = 0x2c9e808                                                                       # 8 mod 16 like the real one (f84868)
f2w = lambda f: struct.unpack('>I', struct.pack('>f', f))[0]; w2f = lambda w: struct.unpack('>f', struct.pack('>I', w))[0]
def val(k):
    if k == 0: return w2f(f2w(rnd.uniform(10, 40)))
    if k == 1: return float(rnd.choice((16.5, 16.75, 17.0, 0.0)))
    if k == 2: return w2f(rnd.getrandbits(31) % 0x7f800000)
    return w2f(rnd.getrandbits(32))
old = new = 0; no = nn = 0
for i in range(12000):
    k = rnd.choice((0, 0, 0, 1, 1, 2, 3)); cnt = rnd.choice((32, 20, 32, 20, 17, 18, 25, 31, 16, 33, 0, 1)) if rnd.random() < .5 else rnd.choice((32, 20)); n = rnd.choice((rnd.randrange(0, 70), rnd.randrange(0, 1 << 30), 0x7fffffff if rnd.random() < .01 else 5))
    v = [val(k if k < 3 or rnd.random() < .1 else 0) for _ in range(33)]; v = [0.0 if x != x and k < 3 else x for x in v]
    d = b''.join(struct.pack('>I', f2w(x) if x == x and abs(x) != float('inf') else rnd.choice((0x7fc00000, 0x7f800000, 0xff800000))) for x in v[:32]) + struct.pack('>II', cnt, n) + bytes(rnd.getrandbits(8) for _ in range(28)); x = v[32] if v[32] == v[32] else 1.0
    if cnt == 33: continue                                                             # the old one would write over its own stack
    m.write(P, d); r = m.call(0x10bc98, P, regs={'f1': x}, check=False); a = m.read(P, len(d)); no += r.n; m.write(P, d); r2 = m.call(nm['med'], P, regs={'f1': x}, check=False); b = m.read(P, len(d)); nn += r2.n
    if n < cnt - 1 or cnt < 17: a = a[:152] + a[156:]; b = b[:152] + b[156:]              # old way: number 16 of the list is what lay on the stack
    ok(a == b and r.ok and r2.ok, 'med', i, k, cnt, n, [(j, a[j:j + 4].hex(), b[j:j + 4].hex()) for j in range(0, len(a), 4) if a[j:j + 4] != b[j:j + 4]], r2.stop)
print('med: 12000 histories,', tot, 'wrong, instructions old / new per call %.0f / %.0f' % (no / 12000, nn / 12000))
for o in ('game',):
    m.costs(o); m.option('mode', 2); d = b''.join(struct.pack('>f', rnd.uniform(12, 25)) for _ in range(32)) + struct.pack('>II', 32, 1000) + bytes(28); m.write(P, d)
    for f in (0x10bc98, nm['med']):
        for _ in range(3): m.clearprofile(); r = m.call(f, P, regs={'f1': 17.3}, check=False); q = m.profile().functions()
        print('%x: %.1f us by the model' % (f, sum(x[2] for x in q) / 3192))
m.option('mode', 0)
# ---- ev3: the queue of an event with n messages; nobody else waits
c0 = tot; Q = {}; log = []
def s130(m):
    q = m.regs.r[3] & M32; log.append(130)
    if Q[q] == 0: log.append('waits'); Q[q] = 1
    Q[q] -= 1; return 0
def s138(m): p = m.regs.r[3] & M32; log.append(138); Q[p - 1000] += 1; return 0
def s133(m): q = m.regs.r[3] & M32; log.append(133); Q[q] = 0; return 0
def s131(m):
    r = m.regs.r; q = r[3] & M32; n = min(r[5] & M32, Q[q]); log.append(131)
    if bad[0]: return 0x80010005 - (1 << 32)
    m.write(r[4] & M32, bytes(rnd.getrandbits(8) for _ in range(32 * n))); m.w32(r[6] & M32, n); Q[q] -= n; return 0
bad = [0]; sc = 0
for n, f in ((130, s130), (138, s138), (133, s133), (131, s131)): m.syscall(n, py=f, args=0, log=False)
EV = 0x246c8a0; keep = m.read(EV, 31 * 20); no = nn = 0
for i in range(3000):
    e = rnd.randrange(31); a = EV + 20 * e; q = rnd.randrange(1, 900); st = rnd.choice((0, 1, 1, 1, 1, 2, 3, 4, 5, 9)); made, man = rnd.choice(((1, 1), (1, 1), (1, 1), (0x1000000, 0x1000000), (0, 1), (1, 0), (0, 0))); bad[0] = rnd.random() < .05
    m.write(a, struct.pack('>5I', made, man, rnd.getrandbits(32), q, q + 1000)); Q = {q: st}; b4 = m.read(EV, 620); log.clear(); r = m.call(0x5d698c + 0, e, check=False) if False else None
    res = []
    for f in ('old', 'new'):
        Q = {q: st}; log.clear(); g = nm['ev3']
        if f == 'old': m.w32(0x5d698c, 0xf821ff81); r = m.call(0x5d698c, e, check=False)
        else: r = m.call(g, e, check=False)
        res.append((Q[q], 'waits' in log, r.ok, m.read(EV, 620) == b4)); (no, nn) if 0 else None
        if f == 'old': no += len([x for x in log if x != 'waits'])
        else: nn += len([x for x in log if x != 'waits'])
    ok(res[0] == res[1] and res[1][2] and res[1][0] == 0 or not made, 'ev3', i, e, st, made, man, bad[0], res, log)
print('ev3: 3000 states,', tot - c0, 'wrong; system calls old / new', no, nn); m.write(EV, keep); m.close(); print('ALL', tot, 'wrong')
