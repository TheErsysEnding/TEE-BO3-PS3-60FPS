"""p3.py snap A B: conflicts between two sets of phases by pair and reason, with one example address"""
import sys; from p2 import *
L = np.load(sys.argv[1]); N = [n for a, n in importlib.import_module(sys.argv[2]).P]; L = split(L, [(0xd0000000, 0xd0100000)]); C = conflicts(L, nums(sys.argv[3]), nums(sys.argv[4])); g = {}
for c in C: g.setdefault((c[2], c[5], c[1], c[3], c[4], c[6], c[7]), []).append(c[0])
for k, v in sorted(g.items(), key=lambda x: (x[0][0], x[0][1], -len(x[1])))[:int(sys.argv[5]) if len(sys.argv) > 5 else 80]: print('%-10s %-10s %-3s %4d words, first %8x last %8x | r %6x w %6x | r %6x w %6x' % (N[k[0]], N[k[1]], k[2], len(v), v[0], v[-1], *k[3:]))
