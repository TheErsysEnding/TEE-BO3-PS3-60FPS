"""sh.py from to ...: compact disassembly (4 columns) of the PPE program"""
import sys; sys.path.insert(0,'@BO3@/src'); A=[int(x,16) for x in sys.argv[1:]]; sys.argv=['x']
import d
for a,b in zip(A[::2],A[1::2]):
    L=['%x %s'%(x,l) for x,l in d.rng(a,b)]; print('== %x'%a)
    for i in range(0,len(L),4): print(''.join('%-40s'%l for l in L[i:i+4]).rstrip())
