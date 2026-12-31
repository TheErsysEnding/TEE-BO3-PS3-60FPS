import sys, collections; sys.dont_write_bytecode = True
src = open('near_jobs.py', encoding='utf8').read(); sys.argv = ['x']; exec(src[:src.index("T0 = 0; bad = 0")]); T0 = 0
s, view, fb, sw = S[0]; snap(s); V_.w = W0; A, _, _ = walk('lold19_%s_0_2.bin' % s, 2, fb); B, _, _ = walk('lold19_%s_2_2.bin' % s, 2, fb)
fa = [d for d in A if d['vp'][1]]; fb_ = [d for d in B if d['vp'][1]]
kk = lambda d: (d['ind'], d['st'].get(0x1680)); print(len(fa), len({kk(d) for d in fa}), collections.Counter(collections.Counter(kk(d) for d in fa).values()))
Bk = {}
for d in fb_: Bk.setdefault(kk(d), []).append(d)
n = 0
for d in fa[:30]:
    q = Bk[kk(d)]; e = q[0]; pa, pb = dict(d['pal']), dict(e['pal']); idx = lambda p: (len(p), min(p) // 4 if p else None, max(p) // 4 if p else None); dif = [k for k in set(d['C']) | set(e['C']) if k < 372 * 4 and d['C'].get(k) != e['C'].get(k)]
    print(d['pos'], e['pos'], 'n', d['n'], 'streams %x %x' % (d['st'][0x1680], d['st'].get(0x16a0, 0)), 'last block', idx(pa), idx(pb), 'same' if pa == pb else 'differs in %d' % sum(pa.get(k) != pb.get(k) for k in set(pa) | set(pb)), 'effective constants that differ', len(dif), (min(dif) // 4, max(dif) // 4) if dif else '', 'record', d['st'].get(-2)[:6], e['st'].get(-2)[:6], 'mask %x' % d['st'].get(0x1ff0, 0), 'direct', sorted(d['vp'][0])[:14])
