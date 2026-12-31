"""call tree upwards: up.py addr depth"""
import pickle, sys, bisect, json
O = '@BO3@/build/wf1/r2_waitdraw/t/'
B, END, starts, T, calls = pickle.load(open(O + 'meta_new.pkl', 'rb'))
sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw'); import v
def own(a): return starts[bisect.bisect_right(starts, a) - 1]
def up(a, d, ind=0, seen=None):
    seen = seen or set()
    for c in calls.get(a, [])[:14]:
        f = own(c); print('  ' * ind + '%x in %x %s' % (c, f, v.NAMES.get(f, '')))
        if d > 1 and f not in seen: seen.add(f); up(f, d - 1, ind + 1, seen)
for q in sys.argv[1:-1]: print('--', q); up(int(q, 16), int(sys.argv[-1]))
