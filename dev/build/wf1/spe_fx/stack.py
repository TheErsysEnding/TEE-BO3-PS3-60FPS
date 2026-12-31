"""stack.py prog..: deepest stack by the call graph (frames out of the prologues).  Indirect calls are listed; recursion is reported"""
import re, sys
sys.setrecursionlimit(10000)
def load(p):
    L = {}
    for l in open('@BO3@/build/wf1/spe_fx/spe/%s.s' % p):
        a, t = l.rstrip('\n').split(': ', 1); L[int(a, 16)] = t.split(' #')[0]
    return L
def graph(L):
    ent = {0x4000}
    for a, t in L.items():
        m = re.match(r'brsl\s+\$0,0x([0-9a-f]+)$', t)
        if m: ent.add(int(m[1], 16))
    for a, t in L.items():
        m = re.match(r'ila\s+\$\d+,(\d+)$', t)
        if m and int(m[1]) in L and int(m[1]) % 8 == 0 and re.match(r'(stqd|il|ori|ai|lqd|br|shli|a |ila|bi|lqr|fsmbi|cwd|rotqby|nop|lnop|hbr)', L[int(m[1])]): ent.add(int(m[1]))
    F = {}
    for f in ent:
        W = [f]; seen = set(); fr = 0; calls = set(); ind = set(); dyn = set()
        ils = {}
        while W:
            a = W.pop()
            while a in L and a not in seen:
                seen.add(a); t = L[a]
                m = re.match(r'il\s+(\$\d+),(-?\d+)$', t)
                if m: ils[m[1]] = int(m[2])
                m = re.match(r'ai\s+\$1,\$1,(-?\d+)$', t)
                if m and int(m[1]) < 0: fr = max(fr, -int(m[1]))
                m = re.match(r'a\s+\$1,\$1,(\$\d+)$', t)
                if m and ils.get(m[1], 0) < 0: fr = max(fr, -ils[m[1]])
                elif m and m[1] not in ils: dyn.add(a)
                m = re.match(r'brsl\s+\$0,0x([0-9a-f]+)$', t)
                if m: calls.add((int(m[1], 16), a)); a += 4; continue
                if t.startswith('bisl'): ind.add(a); a += 4; continue
                m = re.match(r'(br\w*)\s+(?:\$\d+,)?0x([0-9a-f]+)$', t)
                if m:
                    z = int(m[2], 16)
                    if z in ent and z != f: calls.add((z, -a))                    # tail call: frame is gone already
                    else: W.append(z)
                    if m[1] == 'br': break
                if re.match(r'bi\s', t): break
                a += 4
        F[f] = (fr, calls, ind, dyn, len(seen))
    return F
def depth(F, f, path=(), memo={}):
    if f in path: return (0, (f, 'RECURSION'))
    if f in memo: return memo[f]
    fr, calls, ind, dyn, n = F[f]; best = (0, ())
    for c, a in calls:
        if c not in F: continue
        d = depth(F, c, path + (f,), memo)
        d = (d[0] - (fr if a < 0 else 0), d[1])
        if d[0] > best[0]: best = d
    r = (fr + best[0], (f,) + tuple(best[1])); memo[f] = r; return r
if __name__ == '__main__':
    for p in sys.argv[1:]:
        L = load(p); F = graph(L); M = {}; d, w = depth(F, 0x4000, (), M); print('%-22s deepest %d = %x (down to %x)  %s' % (p, d, d, 0x3fc00 - d, ' '.join('%x:%d' % (x, F[x][0]) if x in F else str(x) for x in w)))
        rec = [f for f in F if any(c == f for c, _ in F[f][1])]; print('   direct recursion', ['%x' % x for x in rec], 'indirect calls in', ' '.join('%x(%s)' % (f, ','.join('%x' % a for a in q[2])) for f, q in sorted(F.items()) if q[2])[:900], 'dynamic frames', ' '.join('%x' % f for f, q in F.items() if q[3]))
