"""whoshares.py snap...: which techniques, technique sets and materials reach the four full-screen pixel programs (head in main memory, place in chip memory)"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
import numpy as np, json
T = {'fz': 0x1987148, 'cc': 0x198723c, 'cn': 0x1987244, 'fx': 0x1987140}; OTHER = {'cc0': 0x1987230, 'cn0': 0x1987238, 'fx2': 0x1987150}
for sn in sys.argv[1:]:
    S = Snap(sn); u = lambda a: int(S.u32(a)); print('==', sn)
    J = json.load(open('@BO3@/logs/snap/%s/snap.json' % sn)); R = [(int(r[0], 16), r[1]) for r in J['regions']]; W = []
    pass
    for r in J['regions']:
        a, n, o = int(r[0], 16), r[1], r[3]
        if a >= 0xd0000000: continue
        W.append((a, np.frombuffer(S.arr(a, n), '>u4')))
    def find(vals):
        """addresses of all words that are one of vals"""
        v = np.array(sorted(vals), np.uint32); out = []
        for a, w in W:
            for k in range(0, len(w), 1 << 22):
                x = w[k:k + (1 << 22)].astype(np.uint32); i = np.nonzero(np.isin(x, v))[0]; out += [(a + 4 * (k + int(j)), int(x[j])) for j in i]
        return out
    mats = {n: u(p) for n, p in list(T.items()) + list(OTHER.items())}; ent = {}
    for n, m in mats.items():
        if not m: print(n, 'no material'); continue
        ts = u(m + 24); tl = [k for k in range(37) if u(ts + 12 + 4 * k)]; te = u(ts + 20); e = u(te + 16) if te else 0
        print('%-4s material %x %-34s techset %x techniques %s: technique %x entry %x head %x chip %x' % (n, m, S.cs(u(m), 60), ts, tl, te, e, u(e + 4) if e else 0, u(e + 8) if e else 0), 'head word %08x' % u(u(e + 4)) if e else '')
        for k in tl:
            q = u(ts + 12 + 4 * k); eq = u(q + 16)
            if eq != e: print('       technique type %d %x has another entry %x head %x chip %x' % (k, q, eq, u(eq + 4), u(eq + 8)))
        if n in T: ent[e] = n
    E = find(ent); print('words that point to one of the entries:', [('%x' % a, ent[v]) for a, v in E])
    H = find({u(e + 4) for e in ent}); C = find({u(e + 8) for e in ent} | {u(e + 8) - 0xc0000000 for e in ent}); print('words with a head address:', [('%x' % a, '%x' % v) for a, v in H]); print('words with a chip address:', [('%x' % a, '%x' % v) for a, v in C])
    TE = {a - 16: ent[v] for a, v in E}; Q = find(set(TE)); print('words that point to these techniques:', [('%x' % a, TE[v]) for a, v in Q])
    TS = {}
    for a, v in Q:
        for k in range(37):                                    # which technique set starts so that this is slot k: its name pointer must be a readable string
            b = a - 12 - 4 * k
            try: s = S.cs(u(b), 60)
            except Exception: continue
            if len(s) > 6 and s.isprintable() and '#' in s: TS.setdefault(b, []).append((k, TE[v]))
    print('technique sets:', {'%x' % b: (S.cs(u(b), 50), v) for b, v in TS.items()})
    M = find(set(TS)); print('words that point to these sets (material + 24):', [('%x' % a, '%x' % v, TS[v][0][1], S.cs(u(a - 24), 50) if 0x10000 < u(a - 24) < 0x3a000000 else '-') for a, v in M][:60])
