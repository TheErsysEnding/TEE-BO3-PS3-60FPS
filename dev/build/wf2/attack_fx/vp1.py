"""vp1.py: vertex programs of the effect passes as text -> x/vp_<pool>.txt"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']; A=sys.argv[1:]; sys.argv=['x']
from snapmem import *; from vpdis import dec; import struct
def vprog(S,p):
    w=[int(x) for x in S.words(p,4)]; a=w[1]+16; buf=[]; n=0; out=[]
    while n<4000:
        h=S.u32(a); a+=4; n+=1
        if h in (0x20000,): break
        c=h>>18&0x7ff; m=h&0xffff
        V=[int(x) for x in S.words(a,c)] if c else []; a+=4*c
        if 0xb80<=(m&0x1ffc)<0xc00: buf+=V
        else: out.append(('%x'%(m&0x1ffc),['%x'%v for v in V][:4]))
    return S.cs(w[0],80),out,[tuple(buf[i:i+4]) for i in range(0,len(buf),4)]
if __name__=='__main__':
    S=Snap('r20c')
    for p in (0x13ba310,0x13ba360,0x13ba370,0x13bab40,0x13ba800,0x13bad20,0x13bacd0,0x13bace0):
        n,o,P=vprog(S,p); L=[]
        for i,w in enumerate(P):
            t,e=dec(w); L.append('%3d %s%s'%(i,t,'  END' if e else ''))
            if e: break
        open('@BO3@/build/wf2/attack_fx/x/vp_%x.txt'%p,'w',newline='\n').write(n+'\n'+str(o)+'\n'+'\n'.join(L)+'\n'); print('%x'%p,n,len(P),o)
