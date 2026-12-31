"""chkb.py [Db] [Bb] [folder]: part B in the real lists (bcond.sh): the same draws with the same state; exactly the wall surfaces with up to 4 triangles have lost counter AND condition, all others keep both with the same number;
every condition that is left asks a counter that the depth list of the SAME picture makes for the SAME surface (indices, vertices)"""
import sys, collections; sys.dont_write_bytecode = True; ARG = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import chk
from chk import *
T = 4; bad = []; say = lambda *a: bad.append(' '.join(str(x) for x in a)); dv, bv = (ARG + ['Db', 'Bb'])[:2] if len(ARG) >= 2 else ('Db', 'Bb')
chk.D = '@BO3@/build/wf2/attack_cond/out/b/'
key = lambda d: (d['ind'], d['st'].get(0x1680), d['prim'])
def cmp(s, t, a, b, xa, xb, what):
    """xa, xb: draw -> number (counter or condition)"""
    if len(a) != len(b): say(s, t, 'number of draws', len(a), len(b)); return
    n = collections.Counter()
    for k, (p, q) in enumerate(zip(a, b)):
        d = {r: (p['st'].get(r), q['st'].get(r)) for r in set(p['st']) | set(q['st']) if p['st'].get(r) != q['st'].get(r)}
        if key(p) != key(q) or p['C'] != q['C'] or d: say(s, t, 'draw', k, 'other geometry, constants or state', {hex(r): v for r, v in d.items()}); break
        o, w = xa.get(k), xb.get(k); tri = p['n'] // 3; assert p['n'] % 3 == 0
        want = None if o is not None and tri <= T and (t != 29 or o in wall) else o
        if w != want: say(s, t, 'draw', k, 'triangles', tri, what, 'old', o, 'new', w); break
        n[('no number' if o is None else 'lost' if w is None else 'kept'), min(tri, 6)] += 1
    print(' ', s, t, what, 'by triangles (6 = 6 and more):', {k: v for k, v in sorted(n.items())})
for s, view, fb in (('r20', '1b7e510', 0x1a8ac80), ('fire', '1b7ef40', 0x1997400)):
    snap(s); L = {}
    for v, t in ((('Dold', dv), 29), (('Bold', bv), 0), (('Bold', bv), 7)):
        for i, x in enumerate(v): a, e, end, nw, m = walk(x, s, view, t, fb); r, w = group(a, e); L[t, i] = (a, r, end, nw); (w and say(s, t, x, 'counter commands', w)); (e and e[-1][1] == 'cond' and e[-1][2] is not None and say(s, t, x, 'condition open at the end'))
    # which numbers belong to walls: those that the wall lists ask
    wall = {q['cond'] for t in (0, 7) for q in L[t, 0][0] if q['cond']}; static = {v for v in L[29, 0][1].values()} - wall
    print(s, 'counters in the depth list %d, asked by wall lists %d (list 0: %d, list 7: %d), others %d; words of the lists %s' % (len(L[29, 0][1]), len(wall), sum(1 for q in L[0, 0][0] if q['cond']), sum(1 for q in L[7, 0][0] if q['cond']), len(static), {t: (L[t, 0][3], L[t, 1][3]) for t in (29, 0, 7)}))
    if any(v[0] not in (1, 2) for v in wall): say('kind')
    W2 = {(1, n) for _, n in wall}; wall = {v for v in L[29, 0][1].values() if v[1] in {n for _, n in wall}}
    cmp(s, 29, L[29, 0][0], L[29, 1][0], L[29, 0][1], L[29, 1][1], 'counter')
    for t in (0, 7): cmp(s, t, L[t, 0][0], L[t, 1][0], {k: q['cond'] for k, q in enumerate(L[t, 0][0]) if q['cond']}, {k: q['cond'] for k, q in enumerate(L[t, 1][0]) if q['cond']}, 'condition')
    for i in (0, 1):
        cnt = {}; one = collections.Counter(v[1] for v in L[29, i][1].values()); dbl = [v for v, n in one.items() if n > 1]; dbl and say(s, 'number used twice in the depth list', len(dbl))
        for k, v in L[29, i][1].items(): cnt[v[1]] = L[29, i][0][k]
        no = 0; ok = 0; other = []
        for t in (0, 7):
            for k, q in enumerate(L[t, i][0]):
                if not q['cond']: continue
                c0 = cnt.get(q['cond'][1])
                if c0 is None: no += 1
                elif c0['ind'] == q['ind'] and c0['st'].get(0x1680) == q['st'].get(0x1680): ok += 1
                else: other.append((t, k, q['n'] // 3, c0['n'] // 3))
        print('   ', ('old', 'new')[i], 'conditions with a counter of the same surface %d, of another surface %d %s, WITHOUT a counter in this picture %d' % (ok, len(other), other[:5], no))
        if no: say(s, ('old', 'new')[i], 'condition without a counter', no)
        if other: say(s, ('old', 'new')[i], 'counter of another surface', len(other))
print('ALL RIGHT' if not bad else 'NOT RIGHT:\n  ' + '\n  '.join(bad))
