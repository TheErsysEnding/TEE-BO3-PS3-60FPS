"""unit tests of wake.S: every state of the workers against the rule, sleep and wake-up of a worker, number of calls per picture"""
import sys, random, subprocess; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
CFG = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/wf1/r2_main/live2.json'
B, V = build(CFG); nm = base.SYM['r2_wake']
SY = {k: nm[k] for k in ('wk_add', 'wk_wait', 'wk_slp')}; WK = 0x2c9d800; LIM = 20000; M32 = 0xffffffff; print({k: '%x' % v for k, v in SY.items()})
m = mach('fire', 'main', B, V['1']); w = m.r32(0xded9f8); Q = [0xe46800, 0xe467c0, 0xe468c0, w + 256, w + 1376]; calls = []; m.option('tbstep', 0)
m.hook(0xa3be54, py=lambda m: calls.append(('sig', m.regs.r[3] & M32)) or 0, args=0, log=False); rnd = random.Random(5); n = bad = 0
def need(s, work, cnt, t):
    if not work: return False
    if s == 1: return True
    if s == 0: return cnt >= 2
    return ((t | 1) - s & M32) >= LIM
for i in range(12000):
    t = rnd.getrandbits(40); m.option('tb', t); T = t & M32; slp = rnd.choice((0, 1, 1, 2, 2, 3)); cnt = [rnd.choice((0, 0, 0, 0, 1, 5)) if rnd.random() < .4 else 0 for q in Q]; fn = rnd.choice(('wk_add', 'wk_wait'))
    st = [rnd.choice((0, 1, *[(T - a | 1) & M32 for a in (0, 2, 500, LIM - 2, LIM, LIM + 2, LIM * 7, -100, 0x7fffffff)])) for k in (0, 1)]
    m.w32(0xe46710, slp); [m.w32(q, c) for q, c in zip(Q, cnt)]; m.w32(WK, *st); calls.clear(); r = m.call(SY[fn], 0xe489b0, check=False); s2 = list(m.r32(WK, 2))
    h = need(st[0], 1 if fn == 'wk_add' else any(cnt[:4]), slp, T); a = need(st[1], cnt[4], slp, T); w1 = h or a
    e = [((T | 1) if w1 and s else s) for s in st]; n += 1
    if calls != [('sig', 0xe489b0)] * w1 or s2 != e: bad += 1; print('WRONG', fn, slp, cnt, ['%x' % x for x in st], '%x' % T, calls, ['%x' % x for x in s2]) if bad < 9 else None
print('add/wait', n, 'cases', bad, 'wrong'); bad = 0; r13 = m.start(SY['wk_slp']).r[13] & M32; a = r13 - 28668 & M32; sv = m.r32(a)
def wait(m): m.w32((m.regs.r[1] & M32) + 40, 0, m.regs.r[2] & M32); m.regs.r[2] = 0x1234; calls.append(('wait', m.regs.r[3] & M32, m.regs.r[4] & M32, m.r32(WK, 2))); return 0xffffffff8001000b
m.hook(0xa3bc74, py=wait, args=0, log=False)
for i in range(6000):
    who = rnd.choice((1, 8, None, 0)); cnt = [rnd.choice((0, 0, 0, 1, 5)) if rnd.random() < .5 else 0 for q in Q]; [m.w32(q, c) for q, c in zip(Q, cnt)]; m.w32(WK, 77, 99); m.w32(a, 0 if who is None else w + 160 * who); calls.clear(); r = m.call(SY['wk_slp'], 0xe489b0, 100000, check=False); m.w32(a, sv)
    q = False if who not in (1, 8) else any(cnt[:4]) if who == 1 else cnt[4]; during = (1, 99) if who == 1 else (77, 1) if who == 8 else (77, 99); after = (0, 99) if who == 1 else (77, 0) if who == 8 else (77, 99)
    if len(calls) != 1 or calls[0][:4] != ('wait', 0xe489b0, 50 if q else 100000, during) or m.r32(WK, 2) != after or r.regs.r[3] != 0xffffffff8001000b or r.abi: bad += 1; print('WRONG sleep', who, cnt, calls, m.r32(WK, 2), r.abi) if bad < 9 else None
print('sleep 6000 cases', bad, 'wrong; thread register', hex(r13)); m.close()
for snap in ('r20c', 'fire'):
    for k, words in (('old', []), ('new', V['1'])):
        m = mach(snap, 'main', B if words else (), words); c = [0]; m.w32(WK, 1, 1) if words else None
        def g(m): c[0] += 1; return 'original'
        m.hook(0xa3be54, py=g, args=0, log=False); r = go(m, 'main', snap); print(snap, k, 'calls to wake', c[0], 'instructions', r.n); m.close()
