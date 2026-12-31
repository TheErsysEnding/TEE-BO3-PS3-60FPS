"""pad.py: does anybody read bytes 20..31 of the 128 records at 36db56d8?  The picture runs twice; the second time all these bytes are random before the rest of the picture behind the effect jobs"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); from cmp import *
import numpy as np
def one(sn, noise, over=None):
    S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.run; m.keep(); st = [0]; idx = []
    def run(j):
        n = S.name(j)
        if n == 'fx_post_update':
            idx.append(('before', [hex(v) for v in struct.unpack('>4I', m.read(0x36cfb950 + 2096, 16))]))
            if noise:
                b = bytearray(m.read(PAD, 4096)); g = np.random.default_rng(5).integers(0, 256, 4096, dtype=np.uint8)
                for i in range(4096):
                    if i % 32 >= 20: b[i] = g[i]
                m.write(PAD, bytes(b))
        r = real(j)
        if n == 'fx_post_update': idx.append(('behind', [hex(v) for v in struct.unpack('>4I', m.read(0x36cfb950 + 2096, 16))]))
        return r
    S.run = run; r = S.picture(); C = [(a, len(w)) for a, o, w in m.changed(stack=False)]; C = sorted(set(C) | set(over or [])); D_ = {a: m.read(a, n) for a, n in C}; print(noise, r.stop, idx, len(C), sum(n for a, n in C)); m.close(); return C, D_
for sn in ('fire', 'r20c'):
    C, D0 = one(sn, 0); C1, D1 = one(sn, 1, C); a = {}; b = {}; d = []
    for q, D_ in ((a, D0), (b, D1)):
        for s, w in D_.items():
            for i, v in enumerate(w): q[s + i] = v
    S = Sim(sn, T35); org = S.m
    for k in sorted(set(a) | set(b)):
        x = a.get(k); y = b.get(k)
        if x is None: x = org.read(k, 1)[0]
        if y is None: y = org.read(k, 1)[0]
        if x != y and not pad(k): d.append(k)
    S.m.close(); print(sn, 'bytes changed in the picture', len(a), len(b), 'different outside of the padding:', len(d), [hex(x) for x in d[:10]])
