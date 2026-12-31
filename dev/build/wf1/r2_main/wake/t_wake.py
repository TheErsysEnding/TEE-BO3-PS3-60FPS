"""unit tests of wake.S: every state of the counters against the rule, number of wake-up calls per picture"""
import sys, itertools, random; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
B, V = build('@BO3@/build/wf1/r2_main/wake/live.json')
SY = {'wk_add': 0xd3ee48, 'wk_slp': 0xd3ee8c, 'wk_wait': 0xd3ee00}; WK = 0x2c9b680; LIM = 20000
m = mach('fire', 'main', B, V['1']); w = m.r32(0xded9f8); Q = [0xe46800, 0xe467c0, 0xe468c0, w + 256, w + 1376]; calls = []
m.hook(0xa3be54, py=lambda m: calls.append(('sig', m.regs.r[3] & 0xffffffff)) or 0, args=0, log=False); m.hook(0xa3bc74, py=lambda m: calls.append(('wait', m.regs.r[3] & 0xffffffff, m.regs.r[4] & 0xffffffff)) or 0, args=0, log=False)
tb = [0]
rnd = random.Random(5); n = bad = 0
def tbval(m): return m.regs.tb if hasattr(m.regs, 'tb') else None
for i in range(4000):
    slp = rnd.choice((0, 1, 2, 2, 2, 3)); cnt = [rnd.choice((0, 0, 0, 0, 1, 5)) if rnd.random() < .5 else 0 for q in Q]; fn = rnd.choice(('wk_add', 'wk_wait')); age = rnd.choice((None, 0, 2, 5, LIM - 200, LIM + 5, LIM * 7, -100, 0x7fffffff)); now = rnd.getrandbits(40)
    m.option('tb', now) if False else None
    m.w32(0xe46710, slp); [m.w32(q, c) for q, c in zip(Q, cnt)]
    r0 = m.call(0xdc3ba8 if False else SY[fn], 0xe489b0, check=False) if i < 0 else None
    # time base of the machine: read it with a tiny call first
    m.w32(WK, 0); calls.clear(); m.w32(0xe46710, 2); m.call(SY['wk_add'], 0xe489b0, check=False); t = m.r32(WK); m.w32(0xe46710, slp); calls.clear()
    v = 0 if age is None else ((t - age) & 0xffffffff) | 1; m.w32(WK, v); m.call(SY[fn], 0xe489b0, check=False); got = [c for c in calls]; t2 = m.r32(WK)
    want = slp >= 2 and (fn == 'wk_add' or any(cnt))
    if want and v:
        d = (t - v) & 0xffffffff
        if d < LIM - 100 : want = False
        elif d < LIM + 0: want = None
    n += 1
    if want is not None and (len(got) == 1) != want: bad += 1; print('WRONG', fn, slp, cnt, age, got) if bad < 9 else None
    if got and (got != [('sig', 0xe489b0)] or t2 == 0): bad += 1; print('WRONG call', got, t2)
    if not got and t2 != v: bad += 1; print('WRONG store')
print('add/wait', n, 'cases', bad, 'wrong')
bad = 0
for i in range(3000):
    who = rnd.choice((1, 8, None)); cnt = [rnd.choice((0, 0, 0, 1, 5)) if rnd.random() < .5 else 0 for q in Q]; [m.w32(q, c) for q, c in zip(Q, cnt)]; m.w32(WK, 77); r13 = m.regs.r[13] & 0xffffffff if hasattr(m.regs, 'r') else 0
    r13 = m.start(SY['wk_slp']).r[13] & 0xffffffff if False else r13
    a = (r13 - 28668) & 0xffffffff; sv = m.r32(a); m.w32(a, 0 if who is None else w + 160 * who); calls.clear(); m.call(SY['wk_slp'], 0xe489b0, 100000, check=False); m.w32(a, sv)
    q = 0 if who is None else (cnt[3] or cnt[0] or cnt[1] or cnt[2]) if who == 1 else cnt[4]
    if calls != [('wait', 0xe489b0, 50 if q else 100000)] or m.r32(WK): bad += 1; print('WRONG sleep', who, cnt, calls) if bad < 9 else None
print('sleep 3000 cases', bad, 'wrong; thread register', hex(r13)); m.close()
for snap in ('r20c', 'fire'):
    for k, words in (('old', []), ('new', V['1'])):
        m = mach(snap, 'main', B if words else (), words); c = [0]
        def g(m): c[0] += 1; return 'original'
        m.hook(0xa3be54, py=g, args=0, log=False); r = go(m, 'main', snap); print(snap, k, 'calls to wake', c[0], 'instructions', r.n); m.close()
