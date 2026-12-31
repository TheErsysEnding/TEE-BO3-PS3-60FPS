"""fxvs.py: vertex programs used together with the effect_simple pixel programs, and what they do with the picture coordinate (attribute 8 -> output TEX0)"""
import sys, collections; sys.argv = ['x', 'fire']
from elem3 import *
C = collections.Counter(); PS = collections.Counter(); seen = set()
for x, k, e, ty, ms in el:
    for m in ms:
        if m in seen: continue
        seen.add(m); w = [S.u32(m + 4 * i) for i in range(10)]; ent = bytes(S.rd(w[4], 40))
        for kk in range(37):
            if ent[kk] == 255: continue
            t = S.u32(w[6] + 12 + 4 * kk)
            if S.ok(t):
                for i in range(S.u32(t + 4) & 0xffff):
                    q = t + 8 + 36 * i; v = S.words(q, 9); C[tuple(psname(int(z)) if S.ok(int(z)) else '%x' % z for z in v[:3])] += 1; PS[psname(int(v[2]))] += 1
for k, v in C.most_common(30): print(v, k)
print(PS.most_common(20))
