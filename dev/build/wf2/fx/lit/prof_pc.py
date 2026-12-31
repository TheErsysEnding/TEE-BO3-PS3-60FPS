import sys; sys.argv = ['x']
from t_spe import *
m = Mem(); R = mkpiece.build(); im, pc = mkpiece.image(R, EA, WORK); posb = m.u(0x1967880 + 108) + 16; put = [(EA, pc), (WORK, P32(0, posb, (DST - 0x30000000) | 0x80000000, 0))]
x = run(m, 'jn', im, 19, 0x1997400, put=put, prof='prof.txt'); P = [l.split() for l in open(H + 'spu/prof.txt')]; P = [(int(a, 16), int(c), int(h)) for a, c, h in P if int(a, 16) >= 0x34000]
sy = sorted((v, k) for k, v in R['sym'].items() if 0x34000 <= v < 0x36000); tot = {}
for a, c, h in P: k = [n for v, n in sy if v <= a][-1]; t = tot.setdefault(k, [0, 0]); t[0] += c; t[1] += h
print({k: (v[0], v[1]) for k, v in tot.items()}, 'cycles, instructions'); print(sum(c for a, c, h in P) / 3192, 'us')
T = [l for l in open(H + 'pc/piece.txt')]; I = {}
for l in T:
    q = l.split('\t'); 
    if len(q) > 2 and q[0].strip().endswith(':'): I[int(q[0].strip()[:-1], 16)] = ' '.join(q[2:]).strip()
for a, c, h in sorted(P, key=lambda z: -z[1])[:40]: print('%x %8d %6d  %s' % (a, c, h, I.get(a)))
