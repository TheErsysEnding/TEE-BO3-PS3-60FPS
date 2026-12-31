"""a_numbers.py: which report numbers does the game use in a picture (counters, conditions, time stamps), how are clear / draws / report nested, which state do the draws have"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import walk
for name in sys.argv[1:] or ('frame2', 'frame3'):
    T = walk.load(name); H = T['H']; print('==', name, 'time stamps base', H[14], 'slot', H[15], 'numbers', H[14] + 96 * H[15])
    rep = [e for e in T['events'] if e[1] == 'report']; con = [e for e in T['events'] if e[1] == 'cond']
    for k, L in (('report', rep), ('cond', con)):
        C = collections.defaultdict(list)
        for e in L: C[e[3], e[2] >> 24].append(e[2] >> 4 & 0xfffff)
        for (s, kind), v in sorted(C.items()): print('  %s step %d kind %d: %d, numbers %d..%d, different %d' % (k, s, kind, len(v), min(v), max(v), len(set(v))))
    # nesting: number of draws between clear and report
    ev = [e for e in T['events'] if e[1] in ('clear', 'report') and e[3] == 12]; st = None; cnt = collections.Counter(); D = T['draws']; owner = {}
    for e in ev:
        if e[1] == 'clear': st = e[0]
        else:
            cnt[e[0] - (st if st is not None else -99)] += 1; num = e[2] >> 4 & 0xfffff
            for q in range(st, e[0]): owner.setdefault(q, []).append(num)
    print('  draws between clear and report (step 12):', dict(cnt), '; draws in two counters', sum(1 for v in owner.values() if len(v) > 1))
    a = [d for d in D if d['step'] == 12]; no = [d for d in a if d['n'] not in owner]; print('  draws of step 12: %d, without counter %d' % (len(a), len(no)))
    # does a condition belong to the counter of the same surface?
    byc = collections.defaultdict(list)
    for q, v in owner.items():
        for x in v: byc[x].append(D[q])
    bad = 0; miss = 0; ok = 0; multi = collections.Counter()
    for d in D:
        if d['cond'] is not None and d['cond'] >> 24 == 2:
            x = d['cond'] >> 4 & 0xfffff
            if x not in byc: miss += 1; continue
            m = [y for y in byc[x] if y['idx'] == d['idx']]
            if m: ok += 1
            else: bad += 1
    print('  draws with a condition: same index ranges in the counter %d, other ranges %d, counter not in this picture %d' % (ok, bad, miss))
    keys = [0xa6c, 0xa70, 0xa74, 0x304, 0x308, 0x30c, 0x310, 0x324, 0x328, 0xa68, 0xa78, 0xa7c, 0x394, 0x398, 0x380, 0x1d78, 0x1830, 0x183c, 0x1d84, 0x1ea8]
    for s in (12, 14, 15, 16, 17, 18, 19):
        C = collections.Counter(tuple(('%x' % d['st'][k]) if k in d['st'] else '-' for k in keys) for d in D if d['step'] == s)
        print('  step', s, 'state', ' '.join('%x' % k for k in keys))
        for k, n in C.most_common(14): print('     %5d  %s' % (n, ' '.join(k)))
