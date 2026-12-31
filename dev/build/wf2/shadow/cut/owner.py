"""owner.py: which draws own the texels of the lamp maps that differ between frame1 and frame2 (two sessions, no part of ours in the shadow maps)? Draws the four lamp maps in software with the number of the winning draw"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import ras
F=lambda x: np.frombuffer(np.asarray(x).astype('>u4').tobytes(),'>f4').astype(np.float64)
Z={}; ID={}; DR={}
for rec in ('frame1','frame2'):
    m=M(rec); Z[rec]=m.arr(0xc17b0000,1024*1024,'>u4').reshape(4,512,512).astype(np.int64)>>8; L=[]; last=None
    for o in draws(m,(9,)):
        if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
        g=o.G; mat=(o.C[372:376].tobytes(),g.get(0xa20),g.get(0xa24))
        if mat!=last: L.append([]); last=mat
        L[-1].append(o)
    for k,D_ in enumerate(L):
        g=D_[0].G; ox,oy=f32(g[0xa20]),f32(g[0xa24]); sx,sy,sz,oz=f32(g[0xa30]),f32(g[0xa34]),f32(g[0xa38]),f32(g[0xa28]); X0,Y0=int(round(ox-abs(sx))),int(round(oy-abs(sy))); col=g.get(0x210,0),g.get(0x194,0)
        zb=np.zeros((512,512),np.float64); idb=np.full((512,512),-1,np.int32); tid=np.zeros((512,512),np.int32); cnt=np.zeros(8,np.int64)
        for no,o in enumerate(D_):
            I=indices(o); u,inv=np.unique(I,return_inverse=True); W=world(o,u)
            if W is None: continue
            P=clip(o,W).astype(np.float64); w=np.where(P[:,3]<1e-3,1e-3,P[:,3]); X=P[:,0]/w*sx+ox-X0; Y=P[:,1]/w*sy+oy-Y0; ZZ=P[:,2]/w*sz+oz; T=inv.reshape(-1,3).astype(np.int64); T=T[(P[:,3][T]>1e-3).all(1)]
            ras.tris(X,Y,ZZ,T,zb,idb,no,512,512,1 if g.get(0x183c) else 0,0.,0.,cnt,tid,0,0.,1.)
        ID[rec,k]=idb; DR[rec,k]=D_
        if rec=='frame2': print('lamp',k,'viewport',(ox,oy,sx,sy),'target',[hex(x) for x in col],'draws',len(D_),'texels drawn',int((idb>=0).sum()))
R={}
for k in range(4):
    d=Z['frame1'][k]-Z['frame2'][k]; y,x=np.nonzero(d); own=ID['frame2',k][y,x]; C=collections.Counter(own.tolist())
    print('lamp',k,'values that differ',len(y),' drawn in software and by the chip: %.4f of the texels agree (empty / not empty)'%((Z['frame2'][k]!=np.bincount(Z['frame2'][k].reshape(-1)).argmax())==(ID['frame2',k]>=0)).mean())
    for no,n in C.most_common(8):
        if no<0: print('    %5d on nothing'%n); continue
        o=DR['frame2',k][no]; P=F(o.C[376:380]).reshape(4,4); s=y[own==no]; t=x[own==no]; dd=np.abs(d[y[own==no],t]); print('    %5d of %5d texels of draw %d: triangles %d, index %x, place %s, bones %s, difference %s, box x %d..%d y %d..%d'%(n,int((ID['frame2',k]==no).sum()),no,sum(c for f_,c in o.R)//3,(o.G.get(0x181c,0)&0x7fffffff),np.round(P[3,:3],2).tolist(),skinned(o),collections.Counter(dd.tolist()).most_common(3),t.min(),t.max(),s.min(),s.max()))
