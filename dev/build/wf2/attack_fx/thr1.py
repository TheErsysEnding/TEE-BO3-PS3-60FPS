"""thr1.py: who runs the function around 24a86c: callers upwards and the places that create threads"""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from strref import *
import collections
f=own(0x24a86c); seen={f}; lev=[f]; print('function %x'%f)
for d in range(9):
    nx=[]
    for g in lev:
        cs=e.calls.get(g,[]); up=sorted({own(c) for c in cs}); print('  '*d+'%x called from %s'%(g,['%x'%u for u in up][:12]))
        for u in up:
            if u not in seen: seen.add(u); nx.append(u)
    lev=nx
    if not lev: break
