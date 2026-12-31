"""lampvol.py rec: casters of the lamp maps (step 9) against the lamp's view volume. How many draws lie completely outside of one plane of the volume, tested with
V exact vertices, B box around the vertices in world axes, S sphere around that box.   T = touches a texel (rasterizer, win.py)"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1]; m=M(rec); R=pickle.load(open('@BO3@/build/wf2/shadow/%s_draws.pkl'%rec,'rb')); k=1; L={}
print({a:(type(b).__name__, b if isinstance(b,(int,str,float)) else None) for a,b in R[-1].items()})
cnt=0; cur=None; RR={}
for r in R: RR.setdefault(r['map'],[]).append(r)
def pl(v):
    """planes x+w>=0 ... as rows a,b,c,d of world space"""
    c=[v[:,i] for i in range(4)]; return np.array([c[3]+c[0],c[3]-c[0],c[3]+c[1],c[3]-c[1],c[2],c[3]-c[2]])
for o in draws(m,(9,)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; L[k]=[]; continue
    I=indices(o); W=None if I is None else world(o,np.unique(I)); L[k].append((o,W,len(I) if I is not None else 0,len(L[k])))
for k in L:
    v=None; Z={'all':[0,0],'V':[0,0],'B':[0,0],'S':[0,0],'near':[0,0]}; J=RR.get(k,[]); print('map',k,'draws',len(L[k]),'records',len(J),'vp rows'); tn=0; tt=0
    for (o,W,n,i) in L[k]:
        if W is None: print('no data',i); continue
        P=pl(vpm(o).astype(np.float64)); 
        if v is None: v=P; q=vpm(o); print(np.round(q,4).tolist()); cam=None
        d=W.astype(np.float64)@P[:,:3].T+P[:,3]; Z['all'][0]+=1; Z['all'][1]+=n//3
        out=(d<0).all(0); 
        if out.any(): Z['V'][0]+=1; Z['V'][1]+=n//3
        lo,hi=W.min(0),W.max(0); C=np.array([[ (lo,hi)[a][0],(lo,hi)[b][1],(lo,hi)[c][2]] for a in (0,1) for b in (0,1) for c in (0,1)],np.float64); dc=C@P[:,:3].T+P[:,3]
        if (dc<0).all(0).any(): Z['B'][0]+=1; Z['B'][1]+=n//3
        ce,ra=(lo+hi)/2,np.linalg.norm(hi-lo)/2; ds=(ce@P[:,:3].T+P[:,3])/np.linalg.norm(P[:,:3],axis=1)
        if (ds<-ra).any(): Z['S'][0]+=1; Z['S'][1]+=n//3
    print('  ',{a:tuple(b) for a,b in Z.items()})
