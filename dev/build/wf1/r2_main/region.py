"""region.py : everything the main thread does between the last wait of the drawing lists (3e8240) and the first work of the next scene, by function: ms per picture fire / calm, awake and asleep, with the path"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from csites import *
def site(c, st, f):
    """return address inside f, if f is in the chain"""
    e = prof.E.fend(f)
    for x in st:
        if f < x <= e: return x
    return 0
def inreg(c, st):
    if 0x5b5160 not in c and 0x5b5b88 not in c: return False
    if 0x16dee0 not in c: return True
    s = site(c, st, 0x16dee0)
    if s and s < 0x16e2b4 : return True
    if s and s > 0x16f434: return True
    if 0x41d668 in c: t = site(c, st, 0x41d668); return t > 0x41ec04
    return False
R = {}
for i, n in enumerate(('v20_1', 'v20_0')):
    P, us = load(n)
    for r in P:
        st = [prof.back(int(x)) for x in r[1:] if x]; c = prof.chain([int(r[0]) & 0x7fffffff] + [int(x) for x in r[1:]])
        if not inreg(c, st): continue
        sl = int(r[0]) >> 31; k = ' < '.join(prof.nm(x).split(' ')[0] + (':' + prof.nm(x).split(':')[-1] if ':' in prof.nm(x) else '') for x in c if x not in (0x5b5160, 0x5b5b88, 0x58f774, 0x7c7f7c, 0x7c7e84))
        q = R.setdefault(c[0], [0, 0, 0, 0, collections.Counter()]); q[2 * i + sl] += us; q[4][k] += us
T = [sum(q[j] for q in R.values()) for j in range(4)]; print('region: fire awake %.3f asleep %.3f   calm awake %.3f asleep %.3f' % tuple(T))
mn = float(A[0]) if A else .012
for f, q in sorted(R.items(), key=lambda x: -(x[1][0] + x[1][2])):
    if max(q[0] + q[1], q[2] + q[3]) < mn: continue
    print('%-34s fire %.3f +%.3f  calm %.3f +%.3f' % (prof.nm(f)[:34], *q[:4]))
    for k, v in q[4].most_common(4): print('        %.3f %s' % (v / 2, k[:200]))
