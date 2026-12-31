"""All pixel programs of the recorded pictures as one file for spe/fpotest: fpblob.py out.blob name[,name...] [step ...]   (+ in front of the file name: in the order of drawing, with all repetitions)"""
import sys, struct; A = sys.argv[1:]; sys.argv = ['x', 'hf1']; sys.path.insert(0, '@BO3@/src')
from fpstat import *; from fpopt import parse
SEQ = A[0][0] == '+'; A[0] = A[0].lstrip('+'); O = []; steps = [int(x) for x in A[2:]] or [8, 9, 12, 14, 15, 16, 17, 18, 19, 20, 22, 31, 36, 40]; D = {}
for n in A[1].split(','):
    m = Mem(n)
    for s, a, ct, nd, nv, b in fps(m, steps):
        if not b: continue
        P = parse(b); q = len(P) + sum(i.c is not None for i in P); k = (b[:16 * q], ct); e = D.setdefault(k, [s << 24 | a & 0xffffff, 0]); e[1] += nd; O.append((b[:16 * q], ct, s << 24 | a & 0xffffff, nd))
with open(A[0], 'wb') as f:
    L = O if SEQ else [(b, ct, i, w) for (b, ct), (i, w) in D.items()]; f.write(struct.pack('>I', len(L)))
    for b, ct, i, w in L: f.write(struct.pack('>4I', i, ct, len(b) // 16, w) + b)
print(len(L), 'Programme,', len(D), 'verschieden')
