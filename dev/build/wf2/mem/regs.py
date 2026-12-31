"""regs.py record step[,step] reg[,reg]: distribution of register values per step (draws, indices)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
z, R = load(sys.argv[1]); S = [int(x) for x in sys.argv[2].split(',')]; G = [int(x, 16) for x in sys.argv[3].split(',')]
for s in S:
    k = np.nonzero(z['step'] == s)[0]; print('== step', s, NAMES[s] if s < len(NAMES) else '', len(k), 'rows,', int((z['kind'][k] == 9).sum()), 'clears'); Q = np.array(R[k][:, [g >> 2 for g in G]]); ix = z['idx'][k]
    for j, g in enumerate(G):
        c = collections.Counter(); 
        for v, n in zip(Q[:, j], ix): c[int(v)] += 1
        print('   %04x: %s' % (g, '  '.join('%08x x%d' % (v, n) for v, n in c.most_common(7))))
