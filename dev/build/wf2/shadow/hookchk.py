"""hookchk.py list: do the structures at the hook give the same addresses as the commands the job writes?  position stream, index address, count, matrix, culling, vertex program"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow'); import numpy as np, struct, collections; import cmprun as C
from sm import *; import view as V_
t=int(A[0]); d=np.fromfile('@BO3@/build/wf2/shadow/run/hook%d.bin'%t,'>u4').reshape(-1,1316)
m=C.Mem('@BO3@/build/wf2/shadow/run/old%d.bin'%t); start=V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t+8); G={}; K={}; L=[]; lc=None; vp=None
for a,me,V in walk(m,start):
    if isinstance(me,str): break
    if me==0x20001: lc=V[0]; continue
    ni=me>>16; me&=0xffff
    if me==0x1efc:
        for i,v in enumerate(V[1:]): K[4*V[0]+i]=v
        continue
    for i,v in enumerate(V):
        x=me if ni else me+4*i
        if 0xb80<=x<0xc00: vp=lc
        if x==0x1808:
            if v: cur=[]
            else: L.append((dict(G),dict(K),cur,vp,a))
        elif x==0x1824: cur.append((v&0xffffff,(v>>24)+1))
        else: G[x]=v
print(len(L),'draws in the list,',len(d),'records'); j=0; bad=collections.Counter(); fl=collections.Counter(); cu=collections.Counter(); vps=collections.Counter()
for n,r in enumerate(d):
    R=r[:512].reshape(128,4); g=r[512:528]; rec=r[528:560]; xs=r[560:592]; st=r[592:640]; mat=st[24:40]; w=int(st[8]); cnt=int(R[83][0])&0x7fffffff
    while j<len(L) and not (L[j][0].get(0x181c)==(w&0x7fffffff) and all(L[j][1].get(4*376+i)==int(mat[i]) for i in range(16))): j+=1
    if j>=len(L): print('record without a draw',n); break
    G_,K_,q,vp,a=L[j]; pos=(int(rec[13])+int(xs[8]))&0xffffffff; flags=int(xs[5]); fl[(hex(flags),hex(G_.get(0x1740,0)))]+=1
    bad['pos '+str(G_.get(0x1680)==pos)]+=1; bad['count '+str(sum(x[1] for x in q)==cnt)]+=1; bad['c392 '+str(all(K_.get(4*392+i)==int(xs[i]) for i in range(4)))]+=1; bad['loc '+str(G_.get(0x1820)==(0x10|w>>31))]+=1
    cu[(G_.get(0x183c),G_.get(0x1830))]+=1; vps[hex(vp or 0)]+=1; j+=1
print(bad); print(fl); print(cu); print(vps)
