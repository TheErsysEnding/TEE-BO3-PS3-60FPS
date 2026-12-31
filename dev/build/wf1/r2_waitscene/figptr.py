"""figptr.py snap: for the lines that belong to one or two figures: where stands a pointer to them?  Own object (offset) -> object of the figure (offset) -> ..."""
import sys, json, collections, numpy as np; from pic import *
s = sys.argv[1]; m = pic(s, nuge=1); m.hook(0xe506c, stop=True); r = go(m); A = np.load('figlines_%s.npy' % s); J = json.load(open('figlines_%s.json' % s)); F = J['F']; tab = J['tab']; cent = lambda n: tab + 1592 * n
by = collections.defaultdict(list); cnt = collections.Counter(A[:, 0].tolist())
for l, p, w in A.tolist(): by[p].append((l, w))
def words(a, n): 
    try: return struct.unpack('>%dI' % (n // 4), m.read(a, n))
    except Exception: return ()
P1 = collections.Counter(); P2 = collections.Counter(); un = collections.Counter(); tot = 0; reg = collections.Counter(); T1 = collections.Counter()
for p in range(1, len(F) + 1):
    n = F[p - 1][1]; own = cent(n); base = own >> 7; pr = [(l, w) for l, w in by[p] if cnt[l] <= 2 and not own - 128 < l << 7 < own + 1592]
    if not pr: continue
    OW = words(own, 1592); L1 = {}                                          # pointers in the own object
    for i, v in enumerate(OW):
        if 0x10000 < v < 0x50000000 and v & 3 == 0: L1.setdefault(v, 4 * i)
    kind = m.read(own + 951, 1)[0]
    for l, w in pr:
        tot += 1; a = l << 7; c = [(a - v & ~127, o, v) for v, o in L1.items() if -128 < a - v < 2048]
        if c: d, o, v = min(c, key=lambda x: abs(x[0])); P1[o, d] += 1; T1[o] += 1; continue
        un['%x' % (a >> 16)] += 1
        # second step: pointers in objects that the own object points to
        best = None
        for v, o in L1.items():
            for i, u in enumerate(words(v, 256)):
                if 0x10000 < u < 0x50000000 and -128 < a - u < 1024: best = min(best or (9e9,), (abs(a - u), o, 4 * i, a - u & ~127))
        if best: P2[best[1], best[2]] += 1
print(s, 'private lines outside of the own object', tot, '| known by a pointer in the own object', sum(P1.values()), '| in the second step', sum(P2.values())); print('first step by offset of the pointer:', T1.most_common(20)); print(' with place:', P1.most_common(40)); print('second step (offset in the own object, offset there):', P2.most_common(24)); print('regions of the lines without a first step pointer', un.most_common(20)); m.close()
