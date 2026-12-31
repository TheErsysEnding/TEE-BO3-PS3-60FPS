"""Finds the zombies address of every multiplayer address we use, by comparing code (addresses masked)."""
import sys, pickle
from elfppc import Elf

def mask(x):
    op = x >> 26
    if op == 18: return x & 0xfc000003                          # branch distance
    if op in (14, 15) or 32 <= op <= 55 or op in (12, 13, 24, 58, 62):
        ra = x >> 16 & 31
        if op == 15 or (op != 24 and ra not in (1,)): return x & 0xffff0000   # immediates may be address parts, stack offsets stay
    return x

class F:
    def __init__(s, e):
        s.e = e; s.st = s.starts = e.starts; s.sig = {}; s.by = {}
        for i, a in enumerate(e.starts):
            b = e.starts[i+1] if i+1 < len(e.starts) else e.end
            if b > e.end: b = e.end
            w = e.W[(a-e.B)//4:(b-e.B)//4]
            while w and w[-1] == 0: w = w[:-1]
            k = tuple(map(mask, w)); s.sig[a] = k; s.by.setdefault(k, []).append(a)
    def callees(s, a):
        return [t for c in s.e.callsites(a) for t in [s.e.target(c)]]

def match(A, B):
    M, how = {}, {}
    for k, l in A.by.items():
        if len(l) == 1 and len(k) >= 6 and len(B.by.get(k, [])) == 1: M[l[0]] = B.by[k][0]; how[l[0]] = 'code'
    for _ in range(12):
        n = len(M); inv = set(M.values()); vote = {}
        for a, b in list(M.items()):
            ca, cb = A.callees(a), B.callees(b)
            if len(ca) != len(cb): continue
            for x, y in zip(ca, cb):
                if x in M or x not in A.sig or y not in B.sig or y in inv: continue
                vote.setdefault(x, {}).setdefault(y, 0); vote[x][y] += 1
        for x, v in vote.items():
            y = max(v, key=v.get)
            if len(v) == 1 or v[y] >= 3 * (sum(v.values()) - v[y]): M[x] = y; how[x] = 'calls' + ('=' if A.sig[x] == B.sig[y] else '~')
        if len(M) == n: break
    return M, how

if __name__ == '__main__':
    m, z = F(Elf('@BO3@/input/or_EBOOT.elf')), F(Elf('@BO3@/input/EBOOT.elf'))
    M, how = match(m, z); pickle.dump((M, how), open('../build/match.pkl', 'wb'))
    from collections import Counter
    print(len(m.sig), len(z.sig), 'zugeordnet', len(M), Counter(how.values()))
    import sites as S
    need = [p for p, _ in S.PARENTS] + S.WAITS + S.SLEEPS + sorted(S.NEVER) + sorted(S.NAMES) + [0x59ac44, 0x18e8c, 0x19470, 0x16f68, 0x17294, 0x18df4, 0x62fbd4, 0x62fc50, 0x5bd19c, 0x5e1c84]
    for a in dict.fromkeys(need):
        b = M.get(a); print('%x' % a, S.NAMES.get(a, ''), '-> %x %s Woerter %d/%d' % (b, how[a], len(m.sig[a]), len(z.sig[b])) if b else '-> FEHLT' + (' (kein Funktionsanfang)' if a not in m.sig else ''))
