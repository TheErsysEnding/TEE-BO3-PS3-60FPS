"""cyc.py rec [steps] [min=n]: only the cycles of filt.bin on the recorded lists (no checks)"""
from tfilt import *
if __name__ == '__main__':
    A = sys.argv[1:]; rec = A[0]; ST = [int(x) for x in A[1:] if x.isdigit()] or [12, 16, 19]; hd = {2: int(x[4:]) for x in A if x.startswith('min=')}
    m, base, J, O = runlists(rec, ST, head=hd, prof='prof_%s.txt' % rec); X = [o for o in O if o[0] == 'X']
    print(rec, hd, ' '.join('step %d %.3f ms' % (st, sum(x[2][2] for x in X if x[1][0] == st) / 3.192e6) for st in ST), 'sum %.3f' % (sum(x[2][2] for x in X) / 3.192e6))
