"""soft.py: pixels of step 36 that read the depth copy (statistics of the simulator per draw): per recording the sum, the box around all of them, the share of the picture"""
import sys; REC = {'frame1': 'stat_frame1_draws.txt', 'frame2': 'stat_draws.txt', 'frame3': 'stat3_draws.txt'}; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
from pm import *; from fx import *; import collections
for rec, fn in REC.items():
    m = M(rec, None); L = open('@BO3@/build/wf2/sim/' + fn).read().split('\n'); H = L[0].split(); S = []
    for l in L[1:]:
        v = l.split()
        if len(v) == len(H): d = dict(zip(H, v)); S += [d] if d['step'] == '36' else []
    tot = soft = 0; box = [9999, 9999, -1, -1]; n = nn = miss = 0; P = collections.Counter(); boxes = []
    for a, st, k, G, x in full(m):
        if k != 'DRAW' or not st or st[-1] != 36: continue
        d = S[n] if n < len(S) else None; n += 1
        if d is None: miss += 1; continue
        px = int(d['raster']); vis = int(d['visible']); tot += vis; r = False
        for t in range(16):
            if G.get(0x1a0c + 32 * t, 0) >> 31 and G.get(0x1a00 + 32 * t, 0) & 0xffffff00 == 0xca0000 and G.get(0x1a04 + 32 * t, 0) & 3 == 1: r = True
        if r and vis: soft += vis; nn += 1; b = [int(d[q]) for q in ('x0', 'y0', 'x1', 'y1')]; boxes.append(b + [vis]); box = [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]; P[d['fpshape']] += vis
    print(rec, 'draws of step 36:', n, 'without statistics', miss, '; pixels', tot, '; draws with the depth copy', nn, 'pixels', soft, '; box of all', box, 'of 960x720 = %.2f' % ((box[2] - box[0] + 1) * (box[3] - box[1] + 1) / 691200)); print('   per program shape:', P.most_common(8)); print('   largest boxes:', sorted(boxes, key=lambda b: -(b[2] - b[0] + 1) * (b[3] - b[1] + 1))[:8])
