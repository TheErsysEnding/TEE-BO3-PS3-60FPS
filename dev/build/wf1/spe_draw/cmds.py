"""cmds.py prog: every place that gives a transfer command (wrch 21), its function, the command number when it is a constant nearby, and whether the function waits (rdch 24 / 27) - who calls it"""
from dead2 import *
import bisect, collections
def cmds(p):
    T, b = load(p); R, ct, _ = dead2(p); dead_ = [(x, y) for x, y in R]; F = {0x4000}; call = collections.defaultdict(list)
    for a, t in T.items():
        m = re.match(r'(brsl|brasl)\s+r\d+,0x([0-9a-f]+)', t)
        if m: F.add(int(m[2], 16)); call[int(m[2], 16)].append(a)
    for x, y in dead_: F.add(x)
    # functions of the table
    for a in range(*ct, 4):
        m = re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', T[a])
        if m and 0x4000 <= int(m[1], 0) < 0x24000 and int(m[1], 0) % 8 == 0 and T.get(int(m[1], 0)): F.add(int(m[1], 0))
    F = sorted(F); O = []
    for a in sorted(T):
        t = T[a]
        if t.startswith('wrch rch21'):
            reg = t.split(',')[1]; f = F[bisect.bisect_right(F, a) - 1]; e = F[bisect.bisect_right(F, a)] if bisect.bisect_right(F, a) < len(F) else a + 0x200; c = None; x = a
            while x > max(f, a - 0x200):
                x -= 4; m = re.match(r'(il|ila|ori|ai|or|selb|shufb|a|iohl)\s+%s,(.*)' % reg, T.get(x, ''))
                if m: c = '%s %s' % (m[1], m[2]); break
            q = [T[y] for y in range(f, e, 4) if y in T]; w = ('wait' if any(z.startswith('rdch') and 'rch24' in z for z in q) else '') + (' atom' if any(z.startswith('rdch') and 'rch27' in z for z in q) else '')
            O.append((f, a, c, w, len(call[f]), any(x <= f < y for x, y in dead_)))
    return O, call, T
if __name__ == '__main__':
    for p in sys.argv[1:]:
        O, call, T = cmds(p); print(p); G = {}
        for f, a, c, w, n, d in O: G.setdefault(f, []).append((a, c)); 
        for f, L in G.items(): w, n, d = next((w, n, d) for g, a, c, w, n, d in O if g == f); print('  %5x %-10s callers %3d %s %s' % (f, w, n, 'DEAD' if d else '    ', ' '.join('%x:[%s]' % (a, c) for a, c in L)))
