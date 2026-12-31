"""ord.py: the part 'order' in the simulator: in step 12 the block of the movable models is drawn in front of the block of the static models; conditions are calculated again from the new counters"""
import sys; sys.argv = ['x']; exec(open('@BO3@/build/wf2/attack_cond/final.py', encoding='utf8').read().split("for rec in ('frame2'")[0])
for rec in ('frame2', 'frame3'):
    T = walk.load(rec); D = T['draws']; key = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680), d['mat'])
    Z = [d for d in D if d['step'] == 12]; P = {key(d): d for d in Z}; mov = sorted(P[key(d)]['d'] for d in D if d['step'] == 15 and key(d) in P); s16 = {key(d) for d in D if d['step'] == 16}; s17 = {key(d) for d in D if d['step'] == 17}; s18 = {key(d) for d in D if d['step'] == 18}; s19 = {key(d) for d in D if d['step'] == 19}
    r = []
    for d in Z:
        k = key(d); q = 'mov' if mov[0] <= d['d'] <= mov[-1] else '16' if k in s16 else '17' if k in s17 else '18' if k in s18 else '19' if k in s19 else '?'
        if r and r[-1][0] == q: r[-1][2] = d['d']
        else: r.append([q, d['d'], d['d']])
    print(rec, 'blocks of step 12 (light step in which the surface is drawn, first, last):', [x for x in r if x[2] - x[1] > 3][:14], len(r))
    mb = [x for x in r if x[0] == 'mov' and x[2] - x[1] > 3][0]; sb = [x for x in r if x[0] == '16' and x[2] - x[1] > 3][0]; mv = ['-move', '12:0-%d,%d-%d' % (sb[1] - 1, mb[1], mb[2])]   # these draws first (walls, movable models), then the rest
    pr = [(P[key(d)], d) for d in D if d['step'] == 15 and key(d) in P]; ok = [(a, b) for a, b in pr if sum(n for _, n in a['idx']) > 24 and plain(a['st'], 0x204) and plain(b['st'], 0x206)]
    o = list(mv)
    for x in rg([a['d'] for a, b in ok]): o += ['-set', '12:%s:a6c=206' % x]
    t = sim(rec, *(o + ['-statb', '@BO3_WSL@/build/wf2/attack_cond/out/%s_mv' % rec])); S = st(rec + '_mv'); S0 = st(rec + '_n')
    print(rec, 'order 0,2,1:', [l for l in t.split('\n') if 'RESULT' in l], {s: (sum(1 for k, x in S0.items() if k[0] == s and x['skipped']), sum(1 for k, x in S.items() if k[0] == s and x['skipped'])) for s in (16, 17, 18, 19)}, '(draws skipped per step, before and after)')
    skip = [b['d'] for a, b in ok if S[12, a['d']]['visible'] == 0]; o2 = list(o); q = rg(skip)
    for i in range(0, len(q), 40): o2 += ['-skip', '15:%s' % ','.join(q[i:i + 40])]
    t = sim(rec, *o2); print('   together with the repaired part A, %d draws of step 15 left out:' % len(skip), [l for l in t.split('\n') if 'RESULT' in l])
