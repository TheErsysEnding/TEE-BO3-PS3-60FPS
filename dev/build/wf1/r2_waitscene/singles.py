import sys; from places import *
W = {}
for r in sorted(pl):
    both = pl[r]['fire'] | pl[r]['r20c']
    if len(both) <= 6: 
        for x in both: W.setdefault(x * 4, []).append(r)
for a in sorted(W):
    x = a >> 2; st = []
    for s in S: st.append(('b' if x in MW[s, 'w'][0] else '-') + ('D' if x in MW[s, 'w'][1] else '-'))
    print('%08x %s  fire %08x r20c %08x  written by main before/during: %s' % (a, ' '.join('%x' % r for r in W[a]), rd('fire', x), rd('r20c', x), ' '.join(st)))
