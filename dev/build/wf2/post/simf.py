"""simf.py [name ...]: the forms of forms13.py (and variants) in the simulator beside the originals, frame1"""
import sys; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; A = sys.argv[1:]; sys.argv = ['x']
import simchk, pbsets, forms13
from fx import asm
F = {n: v for n, v in vars(forms13).items() if n[:2] in ('FX', 'CC', 'FZ') and isinstance(v, str)}
PL = {'FX': pbsets.FX, 'CC': pbsets.CC, 'FZ': pbsets.FZ}; J = [(n, PL[n[:2]], asm(t), None) for n, t in F.items() if not A or n in A]
R = simchk.run(J)
for n, a, d, c in J: print(n, '\n    ' + '\n    '.join(x[:230] for x in R.get(n, 'no answer').split('\n')))
