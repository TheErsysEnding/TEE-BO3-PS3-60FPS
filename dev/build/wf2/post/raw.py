from pm import *; from fx import *; import collections
m = M('frame1', None); seen = {}; C = collections.Counter(); sm = {}
for a, st, kind, G, x in full(m):
    if kind == 'DRAW' and st and st[-1] in (2, 15, 23, 45, 46) and G[0x8e4] not in seen:
        p = G[0x8e4]; b = m.rd((0xc0000000 if p & 3 == 1 else 0x30000000) + (p & ~3), 8192); seen[p] = 1
        for w, k in words(b)[0]:
            op = w[0] >> 24 & 63; n = N[op]; inp = any(v & 3 == 1 for v in w[1:1 + max(1, n)])
            u = tuple('%08x' % (w[1 + i] & ~(0x1ffc0000 | 0xe0000000 if i == 0 else 0x70000000 if i == 1 else 0)) for i in range(n, 3)); key = (OP[op], 'in' if inp else '-', 'w3hi %x' % (w[3] >> 21), u, 'fixed' if p & 3 == 1 else 'tpl'); C[key] += 1; sm[key] = '%x' % p
for k, v in sorted(C.items()): print(v, k, sm[k])
