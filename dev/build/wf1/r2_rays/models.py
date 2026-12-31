"""models.py: which words of a model tell all models of the pool apart"""
import sys, collections, itertools; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
m = rig('fire', 'server'); P = []
def st(a): return m.read(a, 64).split(b'\0')[0].decode('latin1')
for a in range(0x12c71f0, 0x13218f8 + 1, 196):
    w = m.r32(a, 49)
    if w[0] > 0x30000000 and m.mapped(w[0], 64):
        nm = st(w[0]); nb = m.read(a + 188, 1)[0]
        if nm.isprintable() and len(nm) > 3: P.append((a, nm, nb, w))
print(len(P), 'models, bones info 0:', sum(p[3][22] == 0 for p in P), 'shapes 0:', sum(p[3][30] == 0 for p in P))
def rot(x, k): return (x << k | x >> 32 - k) & 0xffffffff
def pairs(f):
    C = collections.defaultdict(list)
    for p in P: C[f(p[3])].append(p)
    return sum(len(v) * (len(v) - 1) for v in C.values()), [v for v in C.values() if len(v) > 1]
for name, f in {'bones': lambda w: w[22], 'bones, shapes': lambda w: (w[22], w[30]), 'my check value': lambda w: rot(rot(w[22], 7) ^ w[30], 11), 'name bones shapes (pose)': lambda w: (rot((rot(w[0], 7) ^ w[22]) & 0xffffffff, 11) + w[30]) & 0xffffffff}.items():
    n, v = pairs(f); print(name, n, 'pairs', [[q[1] for q in x[:3]] for x in v[:4]])
for k in range(19, 31): print('+%d' % (4 * k), 'different values', len({p[3][k] for p in P}), 'example', ['%08x' % p[3][k] for p in P[100:104]])
m.close()
