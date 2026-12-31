"""loops.py: is one of the read places that now go through the lines part of a loop that WAITS for somebody (reads the same word again and again)?
For each place: the shortest way back to itself inside the function (instructions, calls and other transfers on it) = the smallest loop around it"""
import sys, collections; from sl import load; from patch_sites import SITES
T = load('entity_offload_spu'); A = sorted(T)
def tgt(x):
    try: return int(T[x][1].split(',')[-1], 16) if '0x' in T[x][1] else None
    except ValueError: return None
FN = sorted({tgt(x) for x in A if T[x][0] in ('brsl', 'brasl') and tgt(x)} | {0x4000}); import bisect; fn = lambda a: FN[bisect.bisect_right(FN, a) - 1]
def succ(x):
    o = T[x][0]
    if o in ('br', 'bra'): t = tgt(x); return [t] if t in T else []
    if o in ('bi', 'iret', 'stop', 'bie', 'bid'): return []
    if o in ('brz', 'brnz', 'brhz', 'brhnz'): return [t for t in (x + 4, tgt(x)) if t in T]
    if o in ('biz', 'binz', 'bihz', 'bihnz', 'brsl', 'brasl', 'bisl'): return [x + 4]
    return [x + 4] if x + 4 in T else []
def loop(s):
    D = {s: None}; q = collections.deque([s])
    while q:
        x = q.popleft()
        for y in succ(x):
            if y == s:
                P = [x]
                while D[P[-1]] is not None: P.append(D[P[-1]])
                return P[::-1]
            if y not in D: D[y] = x; q.append(y)
    return None
if __name__ == '__main__':
    n = 0
    for s in sorted(SITES):
        P = loop(s)
        if P is None: n += 1; continue
        calls = ['%x' % (tgt(x) or 0) for x in P if T[x][0] in ('brsl', 'bisl', 'brasl') and x != s]; tag = [x for x in P if T[x][0] == 'wrch']
        print('%6x in %6x: shortest way back %4d instructions, calls %s%s' % (s, fn(s), len([x for x in P if T[x][0] not in ('nop', 'lnop')]), ' '.join(calls[:12]), ' + %d channel writes' % len(tag) if tag else ''))
    print('places without a way back to themselves:', n, 'of', len(SITES))
