"""p2.py log.npy phases_module A B [n]: conflicts between two sets of phases (numbers like 0-23,25)"""
import sys; from phase import *; import importlib
def nums(s): o = []; [o.extend(range(int(x.split('-')[0]), int(x.split('-')[-1]) + 1)) for x in s.split(',')]; return o
def show(L, N, A, B, n=40):
    L = split(L, [(0xd0000000, 0xd0100000)]); C = conflicts(L, A, B); g = []
    for c in C:                                                       # join neighbours with the same reason
        k = (c[1], c[2], c[5]) + tuple(c[3:5]) + tuple(c[6:8])
        if g and g[-1][2] == k and c[0] - g[-1][1] <= 4: g[-1][1] = c[0]
        else: g.append([c[0], c[0], k])
    print(len(C), 'words in', len(g), 'places')
    for lo, hi, k in g[:n]: print('  %8x..%-8x %-3s %s (r %x w %x) | %s (r %x w %x)' % (lo, hi + 3, k[0], N[k[1]], k[3], k[4], N[k[2]], k[5], k[6]))
    return C
if __name__ == '__main__':
    L = np.load(sys.argv[1]); N = [n for a, n in importlib.import_module(sys.argv[2]).P]; show(L, N, nums(sys.argv[3]), nums(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 40)
