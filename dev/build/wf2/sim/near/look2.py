import sys, collections; sys.dont_write_bytecode = True
src = open('near_jobs.py', encoding='utf8').read(); sys.argv = ['x']; exec(src[:src.index("T0 = 0; bad = 0")]); T0 = 0
for s, view, fb, sw in S:
    snap(s); V_.w = W0; A, _, _ = walk('lold19_%s_0_2.bin' % s, 2, fb); B, _, _ = walk('lold19_%s_2_2.bin' % s, 2, fb); fa = [d for d in A if d['vp'][1]]; fc = [d for d in B if d['vp'][1]]
    for nm, kk in (('index + stream', lambda d: (d['ind'], d['st'].get(0x1680))), ('+ bones', lambda d: (d['ind'], d['st'].get(0x1680), d['pal'])), ('+ bones without the last 8 constants', lambda d: (d['ind'], d['st'].get(0x1680), d['pal'][:-32])), ('+ record', lambda d: (d['ind'], d['st'].get(0x1680), d['st'].get(-2)))):
        a, b = collections.Counter(map(kk, fa)), collections.Counter(map(kk, fc)); print(s, nm, 'same' if a == b else 'different: only old %d, only new %d' % (sum((a - b).values()), sum((b - a).values())))
    kk = lambda d: (d['ind'], d['st'].get(0x1680), d['pal']); B2 = collections.defaultdict(list); [B2[kk(d)].append(d) for d in fc]; un = [d for d in fa if not B2.get(kk(d))]
    for d in un[:3]:
        q = [e for e in fc if (e['ind'], e['st'].get(0x1680)) == (d['ind'], d['st'].get(0x1680))]; best = min(q, key=lambda e: sum(x != y for x, y in zip(d['pal'], e['pal']))); df = [(x[0] // 4, x[0] % 4, '%08x' % x[1], '%08x' % y[1]) for x, y in zip(d['pal'], best['pal']) if x != y]; print('   pos', d['pos'], 'n', d['n'], 'palette', len(d['pal']), len(best['pal']), 'nearest partner', best['pos'], 'differs in', len(df), df[:6])
    # same bones, other record?
    for d in fa:
        q = B2.get(kk(d)); 
        if q and all(e['st'].get(-2) != d['st'].get(-2) for e in q): print('   record differs: pos', d['pos'], q[0]['pos'], d['st'].get(-2), q[0]['st'].get(-2)); break
