"""figs.py rec stat.json step: the skinned draws of a step, grouped by figure (matrix block): place in the picture, vertex work, triangles outside, pixels"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from tric import *
rec,js=sys.argv[1:3]; st=int(sys.argv[3]); m,L,eye=table(rec,js); S=[d for d in L if d.step==st and d.k=='SKIN']; G=collections.OrderedDict()
for d in S:
    I=sm.indices(d); U=np.unique(I); r=view(d,U)
    if r is None: continue
    W,C=r; c=W.mean(0); d.ctr=c; d.rad=np.linalg.norm(W-c,axis=1).max(); d.cl=C; d.nv=len(U); d.lo=W.min(0); d.hi=W.max(0)
    k=None
    for q in G:                                   # same figure: same bones block (first constants) or centre near
        e=G[q][0]
        if np.linalg.norm(e.ctr[:2]-c[:2])<30 and (d.C[:372]==e.C[:372]).mean()>.6: k=q; break
    G.setdefault(k if k is not None else len(G),[]).append(d)
tot=0
for k,ds in G.items():
    w=sum(d.t['vp24']*d.t['vpinst'] for d in ds)/4e6; tot+=w; lo=np.min([d.lo for d in ds],0); hi=np.max([d.hi for d in ds],0); c=(lo+hi)/2
    C=np.concatenate([d.cl for d in ds]); x,y,ww=C[:,0],C[:,1],C[:,3]; f=ww>1; 
    e='x/w %.2f..%.2f y/w %.2f..%.2f'%((x[f]/ww[f]).min(),(x[f]/ww[f]).max(),(y[f]/ww[f]).min(),(y[f]/ww[f]).max()) if f.any() else 'behind the camera'
    print('fig %2d draws %3d..%-3d (%2d) %.3f ms verts %5d tris %5d centre %6.0f %6.0f %6.0f dist %5.0f w %6.0f..%-6.0f %s | raster %d visible %d'%(k,ds[0].no,ds[-1].no,len(ds),w,sum(d.nv for d in ds),sum(sum(n for a,n in d.R) for d in ds)//3,c[0],c[1],c[2],np.linalg.norm(c),ww.min(),ww.max(),e,sum(d.t['raster'] for d in ds),sum(d.t['visible'] for d in ds)))
print('sum %.3f ms'%tot)
