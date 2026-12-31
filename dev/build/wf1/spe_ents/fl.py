"""fl.py prog: functions of an SPE program, size, who calls them, which they call (static)"""
import re, sys, bisect, collections
def load(prog):
    T = {}
    for l in open('@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % prog):
        a, t = l.rstrip('\n').split(': ', 1); T[int(a, 16)] = t
    return T
def funcs(T):
    F = {0x4000}
    for a, t in T.items():
        q = re.match(r'brsl\s+\S+?,0x([0-9a-f]+)', t)
        if q: F.add(int(q[1], 16))
    return sorted(F)
if __name__ == '__main__':
    T = load(sys.argv[1]); F = funcs(T); own = lambda a: F[bisect.bisect_right(F, a) - 1]; C = collections.defaultdict(collections.Counter); K = collections.defaultdict(collections.Counter)
    for a, t in T.items():
        q = re.match(r'(brsl)\s+\S+?,0x([0-9a-f]+)', t) or re.match(r'(br)\s+0x([0-9a-f]+)', t)
        if q and int(q[2], 16) in F and own(a) != int(q[2], 16): C[int(q[2], 16)][own(a)] += 1; K[own(a)][int(q[2], 16)] += 1
        if t.startswith('bisl'): K[own(a)][0] += 1
    for i, f in enumerate(F):
        e = F[i + 1] if i + 1 < len(F) else max(T) + 4
        print('%x %5d  from: %s | calls: %s' % (f, (e - f) // 4, ' '.join('%x%s' % (k, '*%d' % v if v > 1 else '') for k, v in C[f].items()), ' '.join('%x%s' % (k, '*%d' % v if v > 1 else '') for k, v in K[f].items())))
