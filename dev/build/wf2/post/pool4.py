"""pool4.py [snap]: every pass of every technique set in the pool: which pixel programs get the depth copy (argument type 5, stage 1, code picture 14), and all code pictures in use"""
from pool2 import *
def passes():
    for ts in pool(9)[0]:
        for i in range(37):
            t = u(ts + 12 + 4 * i)
            if not t: continue
            n = u(t + 4) & 0xffff
            for p in range(n): q = t + 8 + 40 * p; yield ts, i, q
if __name__ == '__main__':
    C = collections.Counter(); D = collections.defaultdict(set); ty = collections.Counter(); np = 0; nm = {}
    for ts, i, q in passes():
        w = u(q, 10); cn = rd(q + 12, 4); n = sum(cn); np += 1
        for k in range(n):
            a, b = u(w[9] + 8 * k, 2); ty[a >> 24, a >> 16 & 255] += 1
            if a >> 24 == 5: C[a >> 16 & 255, a & 0xffff, b] += 1; D[b].add(w[2]) if a >> 16 & 255 == 1 else None
    print('passes', np, 'argument kinds', dict(ty)); print('code pictures (stage, unit, number): times', sorted(C.items(), key=lambda x: x[0][2]))
    for b in sorted(D): print('%x: %d pixel programs:' % (b, len(D[b])), sorted(name(u(x)) for x in D[b])[:14])
