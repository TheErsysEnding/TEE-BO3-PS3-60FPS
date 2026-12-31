"""sh.py from to [from to ...] [-n columns]: plain disassembly in columns, nothing left out"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import d
n=4
if '-n' in A: i=A.index('-n'); n=int(A[i+1]); del A[i:i+2]
A=[int(x,16) for x in A]
for a,b in zip(A[::2],A[1::2]):
    L=['%x %s'%(x,l) for x,l in d.rng(a,b)]; print('== %x'%a)
    for i in range(0,len(L),n): print(''.join('%-40s'%l for l in L[i:i+n]).rstrip())
