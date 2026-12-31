"""simf14.py: the edge smoothing without condition codes (forms14.py) in the simulator beside the original, picture frame1"""
import sys; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import simchk, pbsets, forms13, forms14; from fx import asm
J = [('FX13', pbsets.FX, asm(forms13.FX13), None)] + [(n, pbsets.FX, asm(getattr(forms14, n)), None) for n in ('FX15', 'FX15A', 'FX15B', 'FX15M')]
R = simchk.run(J)
for n, a, d, c in J: print(n, '\n    ' + '\n    '.join(x[:230] for x in R.get(n, 'no answer').split('\n')))
