"""thr2.py addr..: descriptors that point to a function and the code that builds the address of the descriptor"""
import sys; A=[int(x,16) for x in sys.argv[1:]]; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from strref import *
def dis(a,n):
    import subprocess
    pass
for a in A:
    for d in ptrs(a):
        r=refs(d); q=ptrs(d); print('%x descriptor %x built in %s, pointers to it %s'%(a,d,[('%x'%x,'%x'%own(x)) for x in r][:8],['%x'%x for x in q][:8]))
        for x in q: print('     pointer at %x: used in %s'%(x,[('%x'%y,'%x'%own(y)) for y in refs(x)][:8]))
