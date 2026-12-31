"""copl.py: the surfaces whose counter is 0 only because something of exactly the same depth was drawn before (ge.py): what are they, how many triangles, what would drawing them change (part B draws surfaces with up to 4 triangles always)?"""
import sys; sys.argv = ['x']; exec(open('@BO3@/build/wf2/attack_cond/final.py', encoding='utf8').read().split("for rec in ('frame2'")[0])
key = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680), d['mat'])
for rec in ('frame2', 'frame3'):
    T = walk.load(rec); D = T['draws']; gt = st(rec + '_gt'); ge = st(rec + '_ge'); n = st(rec + '_n'); Z = {d['d']: d for d in D if d['step'] == 12}; L = {}
    for d in D:
        if d['step'] in (16, 17, 18, 19): L[key(d)] = d
    small = [d for d in Z.values() if sum(x[1] for x in d['idx']) <= 12]; print(rec, 'draws of step 12 with up to 4 triangles:', len(small), 'of them walls', sum(1 for d in small if key(d) in L and L[key(d)]['step'] in (17, 18)))
    zero = [d for d in small if gt[12, d['d']]['visible'] == 0 and key(d) in L]; print('   small ones with counter 0:', len(zero), ', of them 0 only because of equal depth:', [d['d'] for d in zero if ge[12, d['d']]['visible']])
    for q in [k[1] for k in gt if k[0] == 12 and gt[k]['visible'] == 0 and ge[k]['visible'] > 0]:
        d = Z[q]; l = L.get(key(d)); x = l and n[l['step'], l['d']]
        t = sim(rec, '-nocond', '-only', '12:*') if 0 else ''
        print('   12:%d triangles %d, light draw %s, skipped %s, box %s, program %s' % (q, sum(v[1] for v in d['idx']) // 3, l and (l['step'], l['d']), x and x['skipped'], [gt[12, q][k] for k in ('x0', 'y0', 'x1', 'y1')], x and x['fpshape']))
        # earlier draws of the depth pass that share vertices positions: same box
        same = [k[1] for k in gt if k[0] == 12 and k[1] < q and all(gt[k][v] == gt[12, q][v] for v in ('x0', 'y0', 'x1', 'y1'))]
        print('       earlier draws with the same box on the screen:', [(k, sum(v[1] for v in Z[k]['idx']) // 3, L.get(key(Z[k])) and (L[key(Z[k])]['step'], L[key(Z[k])]['d'], n[L[key(Z[k])]['step'], L[key(Z[k])]['d']]['fpshape'])) for k in same][:6])
