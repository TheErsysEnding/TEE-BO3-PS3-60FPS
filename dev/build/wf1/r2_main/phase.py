"""phase.py : what the other threads do while the main thread is in each part of the picture: share of the time they are awake, how often both others want the second hardware thread"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from csites import *
PH = [(0x16df98, 0x16e034, 'start+texture round'), (0x16e034, 0x16e2b8, '1538a0 events'), (0x16e2b8, 0x16e2d4, 'physics'), (0x16e2d4, 0x16e7ac, 'to anim_all'), (0x16e7ac, 0x16e7d8, 'figures'), (0x16e7d8, 0x16eb1c, 'after figures'), (0x16eb1c, 0x16eb4c, '16af40+113ae8'), (0x16eb4c, 0x16f21c, 'to 417d00'), (0x16f21c, 0x16f430, 'drawing lists')]
def site(st, f):
    e = prof.E.fend(f)
    for x in st:
        if f < x <= e: return x
    return 0
for n in ('v20_1', 'v20_0'):
    J = json.load(open(prof.D + n + '.prj')); TH = J['threads']; pw = J.get('words', 14); R = prof.load(n, len(TH), pw).astype(np.int64); us = J['frame_ms'] / len(R); T = {}
    for r in R:
        q = r[4:4 + pw]; st = [prof.back(int(x)) for x in q[1:] if x]; c = prof.chain([int(q[0]) & 0x7fffffff] + [int(x) for x in q[1:]])
        if 0x16dee0 in c:
            s = site(st, 0x16dee0); k = next((p[2] for p in PH if p[0] < s <= p[1]), 'scene ?')
            if 0x41d668 in c:
                t = site(st, 0x41d668); k = 'lists: before L31' if t <= 0x41e880 else 'lists: L31' if t <= 0x41e8e4 else 'lists: to 3e8240' if t <= 0x41ec04 else 'lists: behind'
        elif 0xdc3dec in c or 0x1197c8 in c: k = 'prediction c3'
        elif 0x5b5160 in c or 0x5b5b88 in c or 0x58f774 in c: k = 'outside'
        else: k = '?'
        t = T.setdefault(k, collections.Counter()); t['n'] += 1; t['main sleeps'] += int(q[0]) >> 31; w = 0
        for i, th in enumerate(TH):
            if i: a = not int(r[4 + pw * i]) >> 31; t[th] += a; w += a
        t['others>=1'] += w >= 1; t['others>=2'] += w >= 2
        p = r[4 + pw * TH.index('helper'):][:pw]
        if not int(p[0]) >> 31:
            cc = prof.chain([int(p[0]) & 0x7fffffff] + [int(x) for x in p[1:]]); j = [x for x in cc if x not in (0xdcffff, 0x18434, 0x192ec, 0x18c68, 0x188a4, 0x18d70)]; t[('h', j[-1] if j else 0)] += 1
    print(n, 'ms per picture %.2f' % (len(R) * us)); print('%-22s %6s %7s | awake: %s | >=1 >=2 others' % ('main is in', 'ms', 'sleeps', ' '.join('%6s' % t for t in TH[1:])))
    for k in [p[2] for p in PH] + ['lists: before L31', 'lists: L31', 'lists: to 3e8240', 'lists: behind', 'prediction c3', 'outside', 'scene ?', '?']:
        if k not in T: continue
        t = T[k]; print('%-22s %6.2f %6.0f%% |        %s | %3.0f%% %3.0f%%   helper: %s' % (k, t['n'] * us, 100 * t['main sleeps'] / t['n'], ' '.join('%5.0f%%' % (100 * t[x] / t['n']) for x in TH[1:]), 100 * t['others>=1'] / t['n'], 100 * t['others>=2'] / t['n'], ' '.join('%x %.0f%%' % (x[1], 100 * v / t['n']) for x, v in sorted(((x, v) for x, v in t.items() if isinstance(x, tuple)), key=lambda q: -q[1])[:5])))
