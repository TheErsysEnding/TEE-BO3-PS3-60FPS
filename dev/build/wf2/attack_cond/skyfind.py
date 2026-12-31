import sys, struct, re, numpy as np; sys.dont_write_bytecode = True; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import chk
from chk import *
snap('r20'); R = [(b, l, np.array(V_.mm[o:o + l])) for b, l, o in V_.REG if b < 0xc0000000]; print([(hex(b), hex(l)) for b, l, _ in R])
names = {}
for b, l, m in R:
    B = m.tobytes()
    for x in re.finditer(rb'[a-zA-Z0-9_/]*sky[a-zA-Z0-9_/]*\0', B):
        s = x.group()[:-1].decode()
        if x.start() and B[x.start() - 1] == 0: names[b + x.start()] = s
print(len(names), list(names.items())[:60])
def refs(v):
    out = []
    for b, l, m in R: w = m[:l // 4 * 4].view('>u4'); out += [b + 4 * int(i) for i in np.nonzero(w == v)[0]]
    return out
for a, s in names.items():
    if 'skybox' in s or 'skydome' in s or s.startswith('sky'):
        r = refs(a); print(hex(a), s, 'pointers to the name', [hex(x) for x in r[:6]])
        for q in r[:3]: rr = refs(q); print('      pointers to that structure', [hex(x) for x in rr[:10]], len(rr)) if rr else None
