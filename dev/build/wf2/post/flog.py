"""flog.py: the measured variants of my two programs in the log of the other agent's search -> x/fl_edge.pkl, x/fl_colour.pkl = [(cycles, bytes)]"""
import sys, pickle, zlib, collections; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
d = pickle.loads(zlib.decompress(open(A[0] if A else '@BO3@/build/wf2/fpload/res/search_start_seeds_log.pkl', 'rb').read()))
print(type(d), len(d)); n = collections.Counter(); O = {'edge': {}, 'colo': {}}
for g in d:
    for name, no, par, b, v in g:
        n[name, b is not None] += 1
        if name[:4] in O and b is not None: O[name[:4]].setdefault(b, []).append(v)
print([x for x in n.items() if x[0][0][:4] in O])
for k, x in O.items():
    c = collections.Counter(round(min(v), 1) for v in x.values()); print(k, len(x), 'programs', sorted(c.items())[:60])
    pickle.dump([(min(v), b) for b, v in x.items()], open('@BO3@/build/wf2/post/res/fl_%s.pkl' % k, 'wb'))
