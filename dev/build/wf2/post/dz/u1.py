"""u1.py: which draws of step 36 read the depth copy in unit 1 (number in the step) -> x/u1.json {frame: [[from, to], ...]}; also: is anything drawn there with depth writing on, which depth buffer is bound, other units with the copy"""
import sys, json; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
from pm import *; import collections
R={}
for rec in ('frame1','frame2','frame3'):
    m=M(rec,None); n=0; I=[]; W=collections.Counter()
    for a,st,k,G,x in full(m):
        if k!='DRAW' or not st: continue
        s=st[-1]
        if s==23: print(rec,'step 23: target',hex(G.get(0x210,0)),'depth buffer bound',hex(G.get(0x214,0)),'depth test',G.get(0xa74),'depth write',G.get(0xa70),'format %x'%G.get(0x208,0),'location of depth',hex(G.get(0x198,0)))
        if 23<=s<=41: W[(s,'depth write %s'%G.get(0xa70),'test %s'%G.get(0xa74),'depth buffer %x'%G.get(0x214,0))]+=1
        if s!=36: continue
        r=[t for t in range(16) if G.get(0x1a0c+32*t,0)>>31 and G.get(0x1a00+32*t,0)==0xca0000 and G.get(0x1a04+32*t,0)&3==1]
        assert r in ([],[1]),r
        if r: I.append(n)
        n+=1
    L=[]
    for i in I:
        if L and L[-1][1]==i-1: L[-1][1]=i
        else: L.append([i,i])
    R[rec]=L; print(rec,n,'draws in step 36,',len(I),'with the copy:',L); print('  ',dict(W))
json.dump(R,open('@BO3@/build/wf2/post/dz/x/u1.json','w'))
