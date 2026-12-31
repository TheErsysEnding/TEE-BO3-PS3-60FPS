"""Maps data addresses from multiplayer to zombies through matched code; prints how many places agree."""
import sys, pickle, json
from collections import Counter
def refs(e, a, n):
    """[(index, address)] of lis based references in the function"""
    r, out = {}, []
    for i in range(n):
        x = e.W[(a-e.B)//4+i]; op = x >> 26; d, s = x >> 21 & 31, x >> 16 & 31; im = (x & 0xffff ^ 0x8000) - 0x8000
        if op == 15 and s == 0: r[d] = (im << 16) & 0xffffffff
        elif op in (12, 14) and s in r: v = (r[s] + im) & 0xffffffff; out.append((i, v)); r[d] = v
        elif 32 <= op <= 55 or op in (58, 62):
            if s in r: out.append((i, (r[s] + (im & ~3 if op in (58, 62) else im)) & 0xffffffff))
            if op in (32, 33, 34, 35, 40, 41, 42, 43, 58): r.pop(d, None)
        elif op == 18 and x & 1:
            for k in list(r):
                if k < 13: del r[k]
        elif op == 24 and x >> 21 & 31 in r: r[s] = r[d] | x & 0xffff
        elif op == 31 or op in (10, 11): r.pop(s, None) if op == 31 and (x >> 1 & 0x3ff) in (444, 28, 124, 26, 922, 954, 986, 824) else (r.pop(d, None) if op == 31 else None)
        elif op in (7, 8, 13): r.pop(d, None)
        elif op in (20, 21, 23, 25, 26, 27, 28, 29, 30): r.pop(s, None)
    return out
def build(m, z, M, want):
    V = {w: Counter() for w in want}
    for a, b in M.items():
        sa, sb = m.sig[a], z.sig[b]
        if len(sa) != len(sb): continue
        ra = [q for q in refs(m.e, a, len(sa)) if q[1] in V]
        if not ra: continue
        rb = dict(refs(z.e, b, len(sb)))
        for i, v in ra:
            if i in rb: V[v][rb[i]] += 1
    return V
if __name__ == '__main__':
    from match import F; from elfppc import Elf
    m, z = F(Elf('@BO3@/input/or_EBOOT.elf')), F(Elf('@BO3@/input/EBOOT.elf')); M, how = pickle.load(open('../build/match.pkl', 'rb'))
    c = json.load(open('bo3mp107.json')); K = ('modlist', 'pool', 'workers', 'nworkers', 'threads', 'maxfps', 'vsync'); W = {k: int(c[k], 16) for k in K}
    V = build(m, z, M, W.values())
    for k in K: print(k, '%x' % W[k], [('%x' % a, n) for a, n in V[W[k]].most_common(4)])
    print('ctrlslot', [hex(v[2]) for v in z.e.T.values() if v[1] == 0xa547adde])
    e = z.e; print('main calls', [hex(x) for x in e.calls.get(M[0x59ac44], [])])
    print('server: callers of 5e7d08', [(hex(x), hex(max(s for s in e.starts if s <= x))) for x in e.calls[0x5e7d08]], 'MP callers', [(hex(x), hex(max(s for s in m.e.starts if s <= x))) for x in m.e.calls[0x5f3994]])
    for f, t in ((0x5f3a3c, 'MP server'),):
        for x in m.e.callsites(f): y = m.e.target(x); print(t, hex(x), hex(y), '->', hex(M.get(y, 0)))
    for s in (b'server:', b'sv_snapshot', b'RB_Draw3D c='):
        for q, n in ((m, 'MP'), (z, 'ZM')):
            i = q.e.f.find(s); l = []
            while i >= 0 and len(l) < 6: l.append(i); i = q.e.f.find(s, i+1)
            print(n, s, [q.e.f[j-20 if s == b'sv_snapshot' else j:j+24] for j in l], [hex(j+0x10000) for j in l])
