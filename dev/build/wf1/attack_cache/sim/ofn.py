"""ofn.py: every function of the figures program that starts transfers: commands, checks (heqi), waits, callers, reachable from 4000?"""
import sys, os, bisect, re, collections
from sl import load
T = load(os.environ.get('SPEPROG', 'entity_offload_spu')); A = sorted(T)
tgt = lambda x: int(x.split(',')[-1], 16)
BR = ('br', 'brz', 'brnz', 'brhz', 'brhnz', 'bra')
F = {tgt(T[a][1]) for a in A if T[a][0] == 'brsl'} | {0x4000}
for a in A:                                          # addresses of functions in ila
    if T[a][0] == 'ila':
        v = int(T[a][1].split(',')[-1], 0)
        if 0x4000 < v < 0x21cd0 and v % 8 == 0 and v in T and T.get(v - 4, ('', ''))[0] in ('bi', 'nop', 'lnop', 'br'): F.add(v)
F = sorted(F); fn = lambda a: F[bisect.bisect_right(F, a) - 1]
C = collections.defaultdict(set); K = collections.defaultdict(list)
for a in A:
    o, x, _ = T[a]
    if o == 'brsl': C[fn(a)].add(tgt(x)); K[tgt(x)].append(a)
    elif o in BR and '0x' in x and fn(tgt(x)) != fn(a): C[fn(a)].add(fn(tgt(x))); K[tgt(x)].append(a)
    elif o == 'ila':
        v = int(x.split(',')[-1], 0)
        if v in F: C[fn(a)].add(v); K[v].append(-a)
S = set(); q = [0x4000]
while q:
    f = q.pop()
    if f in S: continue
    S.add(f); q += list(C[f])
if __name__ == '__main__':
    print('functions', len(F), 'reachable', len(S), 'not reachable', sum(1 for f in F if f not in S), 'bytes', sum((F[i + 1] if i + 1 < len(F) else 0x21ce0) - F[i] for i in range(len(F)) if F[i] not in S))
    for i, f in enumerate(F):
        e = F[i + 1] if i + 1 < len(F) else 0x21ce0; R = [a for a in range(f, e, 4) if a in T]
        if not any(T[a][0] == 'wrch' and T[a][1].startswith('rch21') for a in R): continue
        v = {}; cm = []
        for a in R:
            o, x, _ = T[a]
            if o == 'il': v[x.split(',')[0]] = int(x.split(',')[1], 0)
            if o == 'wrch' and x.startswith('rch21'): cm.append('%x' % v.get(x.split(',')[1], -1))
        w = sum(1 for a in R if T[a][0] == 'rdch' and x and 'rch24' in T[a][1]); wa = sum(1 for a in R if T[a][0] == 'rdch' and 'rch27' in T[a][1]); h = ['%x' % a for a in R if T[a][0] == 'heqi']
        print('%x size %4d %s commands %-14s waits %d atomic status %d checks %s callers %s' % (f, e - f, 'live' if f in S else 'DEAD', ','.join(cm), w, wa, len(h), ' '.join(('%x' % abs(c)) + ('' if fn(abs(c)) in S else '!') + ('*' if c < 0 else '') for c in K[f])[:150]))
