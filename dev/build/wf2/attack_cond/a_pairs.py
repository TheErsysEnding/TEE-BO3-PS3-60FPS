"""a_pairs.py: movable models of step 15 and their draws in step 12: state of both, order, equal geometry twice"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import walk
for name in sys.argv[1:] or ('frame2', 'frame3'):
    T = walk.load(name); D = T['draws']; print('==', name)
    K = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680), d['mat'])
    A = [d for d in D if d['step'] == 12]; B = [d for d in D if d['step'] == 15]
    by = collections.defaultdict(list)
    for d in A: by[K(d)].append(d)
    P = [(d, by[K(d)]) for d in B]; print('step 15 draws', len(B), 'with partner', sum(1 for d, m in P if m), 'more than one partner', sum(1 for d, m in P if len(m) > 1))
    S = [0x1820, 0x1738, 0x173c, 0xa60, 0xa64, 0xa68, 0x394, 0x398, 0xa00, 0xa04, 0x8c0, 0x8c4, 0x200, 0x204, 0x1830, 0x1834, 0x183c, 0x1d78, 0xa78, 0xa7c, 0x1478, 0x3b0, 0x1d7c]
    df = collections.Counter()
    for d, m in P:
        for y in m:
            for r in S:
                if d['st'].get(r) != y['st'].get(r): df['%x: %s -> %s' % (r, *('%x' % q['st'][r] if r in q['st'] else '-' for q in (y, d)))] += 1
    print('  different state between the passes (depth -> lit):', dict(df))
    C = collections.Counter((bool(m), '%x' % d['st'][0xa70], d['st'][0x304], d['st'][0x183c], '%x' % d['st'].get(0x328, 0), '%x' % d['st'].get(0x1478, 0)) for d, m in P); print('  (partner, depth write, alpha test, culling, stencil, clip planes) draws'); [print('    ', k, n) for k, n in sorted(C.items())]
    # equal geometry drawn twice inside step 15 / step 12
    for nm, L in (('12', A), ('15', B)):
        c = collections.Counter(K(d) for d in L); print('  step', nm, 'surfaces drawn more than once with the same indices + matrix:', sum(1 for v in c.values() if v > 1))
    # order: is the order of the partners the same?
    o = [m[0]['n'] for d, m in P if m]; print('  order of partners rising:', all(x < y for x, y in zip(o, o[1:])), '; step 12 numbers', min(o) - A[0]['n'], '..', max(o) - A[0]['n'])
    # constants 372..399: which differ between the passes
    dc = collections.Counter()
    for d, m in P:
        for y in m:
            for q in range(372, 400):
                if d['c'].get(q) != y['c'].get(q): dc[q] += 1
    print('  vertex constants 372..399 that differ in pairs:', dict(dc))
