import sys, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload', '@BO3@/src']; import os; os.chdir('@BO3@/build/wf2/fpload'); sys.argv = ['x']; from states import *
S = Snap('r20c'); A = {x['pool']: x for x in assets(S)}; P, nm, bad = walk(S); C = collections.Counter(); E = collections.Counter()
for p, d in P.items():
    fx = p in A and A[p]['name'].startswith('effect_simple')
    for (b0, b1), n in d['st'].items(): C[fx, b0 >> 11 & 7, '%x' % (b0 & 0x7ff), '%x' % (b0 >> 16), '%08x' % b1] += n
print(nm, 'materials'); [print(k, n) for k, n in sorted(C.items(), key=lambda t: (-t[0][0], -t[1])) if k[0] or n > 30]
