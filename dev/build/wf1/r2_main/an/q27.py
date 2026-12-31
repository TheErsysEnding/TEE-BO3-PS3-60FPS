import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
CR = collections.defaultdict(set)
for f, S in G.items():
    for t in S: CR[t].add(f)
def up(f, d=3, seen=None):
    seen = seen or set(); r = []
    for c in sorted(CR.get(f, ())):
        r.append('%x' % c + ('(' + ' '.join(up(c, d - 1, seen | {f})) + ')' if d > 1 and c not in seen else ''))
    return r[:12]
for lo, hi in ((0x27fc060, 0x27fc0b0),):
    for f, L in sorted(users(lo, hi).items()): print('%x:' % f, ' '.join('%x:%x%s' % (a, v, 'w' if 36 <= o <= 39 or 44 <= o <= 45 else 'r' if o >= 32 else 'a') for a, v, o in L[:14]), '| from', ' '.join(up(f, 3))[:300])
