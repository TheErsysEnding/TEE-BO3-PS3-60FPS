"""reach.py fn[,fn] lo hi [stop=..]: for every function in lo..hi that fn can reach by direct calls: the shortest path"""
import sys; from closure import *
from collections import deque
F = [int(x, 16) for x in sys.argv[1].split(',')]; lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16); O = dict(x.split('=') for x in sys.argv[4:]); stop = {int(x, 16) for x in O.get('stop', '').split(',') if x}
def bfs(F):
    S = {}; Q = deque((f, 0) for f in F)
    while Q:
        f, p = Q.popleft()
        if f in S or f in stop or f in STOP0 or f >= E.end: continue
        S[f] = p
        if lo <= f < hi: continue
        for a, t in out(f)[0]: Q.append((fs(t), f))
    return S
S = bfs(F); L = [f for f in sorted(S) if lo <= f < hi]; print(len(S), 'functions,', len(L), 'in the range')
for f in L[:int(O.get('n', '30'))]: print('  ', path(S, f))
