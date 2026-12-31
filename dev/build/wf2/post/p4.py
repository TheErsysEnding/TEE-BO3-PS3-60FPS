"""p4.py [rec]: all commands of step 45 between the draws of the first small passes (why does pass 4, 160x90, take 0.136 ms?)"""
import sys
from pm import *
rec=sys.argv[1] if len(sys.argv)>1 else 'frame1'; m=M(rec); s=best(m); base,slot,ng=m.h[14],m.h[15],len(NAMES); st=[]; n=-1; G={}
lo,hi=(int(x) for x in sys.argv[2].split('-')) if len(sys.argv)>2 else (3,5)
out=[]
for a,me,V in walk(m,s):
    if isinstance(me,str): break
    if me>=0x20000: continue
    ni=me>>16; me&=0xffff
    if me==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng: 
            if k&1: st.pop() if st else 0
            else: st.append(k>>1)
            if k==90: n=0
        if st and st[-1]==45: out.append('   REPORT %x'%V[0])
        continue
    if 45 not in st: 
        for i,v in enumerate(V): G[me if ni else me+4*i]=v
        continue
    for i,v in enumerate(V):
        x=me if ni else me+4*i; ch='' if G.get(x)!=v else ' (same)'; G[x]=v
        if lo<=n<=hi: out.append('%d %04x %08x%s'%(n,x,v,ch))
        if x==0x1808 and v==0: n+=1; out.append('---- draw %d done: target %dx%d fmt %x off %x pitch %x  FP %x  tex0 %x %x'%(n-1,G.get(0x200,0)>>16,G.get(0x204,0)>>16,G.get(0x208,0),G.get(0x210,0),G.get(0x20c,0),G.get(0x8e4,0),G.get(0x1a00,0),G.get(0x1a04,0)))
print('\n'.join(out))
