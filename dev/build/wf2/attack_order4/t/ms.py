import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); A=sys.argv[1:]; sys.argv=['x']; from h4 import *
sc=Scene(A[0],A[1]=='1'); a,b=int(A[2],16),int(A[3],16); w=[sc.m.u(x) for x in range(a,b,4)]; i=0
while i<len(w):
    v=w[i]; at=a+4*i
    if v&0xe0000003==0x20000000: print('%x JUMP %x'%(at,(v&0x1ffffffc)+0x30000000)); i+=1; continue
    if v&3==2: print('%x CALL %x'%(at,(v&0x1ffffffc)+0x30000000)); i+=1; continue
    if v==0x20000: print('%x RETURN'%at); i+=1; continue
    n=v>>18&0x7ff; print('%x %s%04x x%d: %s'%(at,'ni ' if v>>30&1 else '',v&0xfffc,n,' '.join('%x'%x for x in w[i+1:i+1+min(n,10)]))); i+=1+n
