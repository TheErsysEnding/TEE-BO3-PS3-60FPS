"""tight.py in.elf out.elf plan.json      the dense layout in two steps (for POST= of make.sh): relayout.py, then heat.straight = calls and jumps of old code go straight into the copy.
Writes in.map.json (map of relayout.py + "direct": {address: [word before, word now]}) and in.pre.elf."""
import sys, json; sys.path.insert(0, '@BO3@/src/layout'); A = sys.argv[1:]; sys.argv = ['x']
from relayout import relayout; from quick import quick; import heat
g = open(A[0], 'rb').read(); base = A[0].rsplit('.', 1)[0]; open(base + '.pre.elf', 'wb').write(g); f, J, info = relayout(g, json.load(open(A[2]))); print(info)
n, bad = quick(g, f, J); print(n, 'places checked,', len(bad), 'wrong', bad[:5]); assert not bad
G, e, fl = heat.load(); h, D = heat.straight(G, f, J, fl.f > 0); w = lambda q, a: q[a - 0x10000:a - 0xfffc].hex()
assert all(w(g, int(a, 16)) == x == w(f, int(a, 16)) and w(h, int(a, 16)) == y for a, (x, y) in D.items()) and not set(D) & set(J['old_changed'])       # every word is still the one of the program before
J['direct'] = D; json.dump(J, open(base + '.map.json', 'w', newline='\n')); open(A[1], 'wb').write(h); print(len(D), 'words lead straight into the copy')
