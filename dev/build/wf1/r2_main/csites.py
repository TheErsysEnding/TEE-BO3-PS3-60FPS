"""sites.py fn [min ms] [names]: every call site of a function in program order with the recorded time below it (fire v20_1 / calm v20_0), main thread"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, prof, json
from elfppc import Elf
NEW = Elf('@BO3@/build/patch/zm_t35s.elf'); ORG = prof.E
def word(E, a): return int(E.W[(a - E.B) // 4]) if hasattr(E.W, '__getitem__') else 0
def tgt(w, a):
    if w >> 26 != 18: return None
    d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; return (a + d) & 0xffffffff, w & 1
def load(name, th='main'):
    J = json.load(open(prof.D + name + '.prj')); TH = J['threads']; R = prof.load(name, len(TH), J.get('words', 14)).astype(np.int64); i = TH.index(th); pw = J.get('words', 14); return R[:, 4 + pw * i:4 + pw * i + pw], J['frame_ms'] / len(R)
def site_times(P, us, f, e):
    C = collections.Counter(); S = collections.Counter(); own = [0, 0]
    for r in P:
        st = [prof.back(int(x)) for x in r[2:] if x]; sl = r[0] >> 31; pc = int(r[0]) & 0x7fffffff
        if f <= pc < e: own[sl] += 1
        lr = prof.back(int(r[1])); hit = None
        for x in st + ([lr] if not (f <= pc < e) else []):
            if f < x <= e: hit = x
        if hit is None: continue
        C[hit] += 1; S[hit] += sl
    return C, S, own
if __name__ == '__main__':
    f = int(A[0], 16); e = prof.E.fend(f); mn = float(A[1]) if len(A) > 1 else 0; res = []
    for n in ('v20_1', 'v20_0'):
        P, us = load(n); C, S, own = site_times(P, us, f, e); res.append((C, S, us, own))
    print('%x..%x own fire %.3f calm %.3f' % (f, e, res[0][3][0] * res[0][2], res[1][3][0] * res[1][2]))
    tot = [0, 0]
    for a in range(f, e, 4):
        w = word(ORG, a); t = tgt(w, a); w2 = word(NEW, a); t2 = tgt(w2, a)
        call = (t and (t[1] or not f <= t[0] < e)) or w == 0x4e800421
        c = [(q[0].get(a + 4, 0) * q[2], q[1].get(a + 4, 0) * q[2]) for q in res]
        if (call or c[0][0] or c[1][0]) and max(c[0][0], c[1][0]) >= mn: print('%x  %-22s fire %6.3f (asleep %5.3f)  calm %6.3f (asleep %5.3f)' % (a, (('bl ' if t[1] else 'b ') + '%x' % t[0] if t else 'bctrl' if w == 0x4e800421 else '?%08x' % w) + ((' -> ' + '%x' % t2[0]) if t2 and w2 != w else ''), *c[0], *c[1]))
