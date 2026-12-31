"""Load-hit-store: a load from an address that was written a few instructions before has to wait until the store has reached the L1 (some 40 to 60 cycles on this processor).
lhs.py profile thread [top]   looks for such pairs in the straight code before every instruction that costs time and adds them up per load"""
import sys, re, json, collections; sys.path.insert(0, '@BO3@/src'); NAME, TN = sys.argv[1:3]; TOP = int(sys.argv[3]) if len(sys.argv) > 3 else 40; sys.argv = ['x']
import prof, d, numpy as np
ST = re.compile(r'^(stb|sth|stw|std|stfs|stfd|stfiwx|stvewx|stvx|stwx|stbx|sthx|stdx|stfsx|stfdx|stwu|stbu|stfsu)\s+(\S+)$')
LD = re.compile(r'^(lbz|lhz|lha|lwz|lwa|ld|lfs|lfd|lvx|lvlx|lvewx|lwzx|lbzx|lhzx|lhax|lwax|ldx|lfsx|lfdx)\s+(\S+)$')
def adr(a):
    """address as (base, offset) or (sorted registers)"""
    p = a.split(',')
    m = re.match(r'^(-?(?:0x)?[0-9a-f]+)\((r\d+)\)$', p[-1])
    if m: return (m[2], int(m[1], 0))
    if len(p) == 3: return ('x',) + tuple(sorted(x for x in p[1:] if x not in ('0', 'r0')))
    return None
def pair(pc):
    """(load, store) when the instruction at pc, or one shortly before it, loads what was stored shortly before"""
    for k in range(0, 9):
        a = pc - 4 * k; t = d.line(a); m = LD.match(t)
        if t.split()[0:1] and t.split()[0] in ('b', 'blr', 'bctr') and k: return None
        if not m: continue
        x = adr(m[2]); 
        if not x: continue
        for j in range(1, 26):
            u = d.line(a - 4 * j); n = ST.match(u)
            if u.split()[0:1] and u.split()[0] in ('blr', 'bctr', 'b'): break
            if n:
                y = adr(n[2])
                if y == x: return a, a - 4 * j
                if x[0] != 'x' and y and y[0] == x[0] and y[0] != 'x' and 0 <= x[1] - y[1] < 8 and n[1] in ('std', 'stfd'): return a, a - 4 * j
                if n[1] == 'stvewx' and x[0] == 'r1': return a, a - 4 * j
    return None
J = json.load(open(prof.D + NAME + '.prj')); nt = len(J['threads']); th = J['threads'].index(TN); per = J.get('words', 14); R = prof.load(NAME, nt, per); T = R[:, 4 + per * th].astype(np.int64); k = J['frame_ms'] / len(T); T = T[T >> 31 == 0]
C = collections.Counter(T.tolist()); L = collections.Counter(); F = collections.Counter(); S = {}
for p, c in C.items():
    q = pair(p)
    if q: L[q] += c; F[prof.fstart(p)] += c
print('%s: %.2f von %.2f ms hinter solchen Paaren' % (TN, sum(L.values()) * k, len(T) * k))
for (a, b), c in L.most_common(TOP): print('%6.3f ms  %x in %s:  %s  | geschrieben %x: %s' % (c * k, a, prof.nm(prof.fstart(a)), d.line(a), b, d.line(b)))
print('je Funktion:', '  '.join('%x %.2f' % (f, c * k) for f, c in F.most_common(40)))
