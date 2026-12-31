"""tr1.py: factor byte and second texture coordinates of the effect draws, with the material: does the mark 'one picture' hold for every corner of all recordings"""
import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *; import pickle, collections
MK,two=pickle.load(open('@BO3@/build/wf2/attack_fx/x/marks_r20c.pkl','rb')); 
from fxlib import snap
S=snap(); T={}
# material by its three textures (chip addresses) and constants
import fxmat0
for r in fxmat0.rows():
    pass
for rec in ('frame1','frame2','frame3','hf0','hf1'):
    m=M(rec); C=collections.Counter(); bad=0; n=0
    for d in draws(m,[31,36,41]):
        if not d.prim or not (d.G.get(0x1764,0)>>4&15): continue
        if d.G.get(0x1764)&0xff!=0x44: continue
        I=indices(d)
        if I is None or not len(I): C['no indices']+=1; continue
        U=np.unique(I); b=attr(d,9,U); uv=attr(d,8,U); c=attr(d,3,U)
        if b is None or uv is None: C['no data']+=1; continue
        f=b[:,0]; same=(uv[:,:2]==uv[:,2:4]).all(1); n+=len(U)
        key=('f=0 all' if (f==0).all() else 'f>0 some', 'zw=xy all' if same.all() else 'zw=xy some' if same.any() else 'zw!=xy'); C[key]+=1
        x=(f>0)&~same; C['corners f>0 and zw!=xy']+=int(x.sum()); C['corners f=0 and zw!=xy']+=int(((f==0)&~same).sum()); C['corners f>0 zw=xy']+=int(((f>0)&same).sum()); C['corners f=0 zw=xy']+=int(((f==0)&same).sum())
        if ((f==0)&~same).any(): C['draw with f=0 and other zw: zw values '+str(uv[(f==0)&~same][:1].tolist())]+=1
    print(rec,n,'corners',dict(C))
