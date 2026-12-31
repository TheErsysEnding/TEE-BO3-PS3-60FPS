"""slab.py rec: which casters of the two sun maps can touch a texel that the picture may read, for several exact descriptions of the possible receivers
S1 part of the view pyramid that uses the map (near map: view depth < 1/k, far map: 0.75/k .. 4/k with k = factor of TEX4.w), S2 = S1 cut by the height range of everything drawn in the main view,
S3 = boxes of the single surfaces of the main view (clipped by S1, grid of 8 texels), S4 = visible points (needs read2.py; not known beforehand, lower limit)"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
from frust_ import hull, cut
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; MG=float(sys.argv[2]) if len(sys.argv)>2 else 3; m=M(rec); cf=lambda o:np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4).astype(np.float64)
main=[o for o in draws(m,(12,15,16,17,18,31)) if not isinstance(o,tuple) and o.prim]; o=[o for o in main if o.step==12 and not skinned(o)][0]; c=cf(o); eye=-c[379,:3]; V=c[372:376]
lit=[o for o in main if o.step==15 and o.C[396,3]][0]; kk=cf(lit)[396:400]; print('eye',eye,'TEX4.w row',kk[:,3]); fw=V[:3,3]; K=np.linalg.norm(kk[:3,3]); print('1/k %.2f: near map up to %.1f, blend from %.1f, end of shadow %.1f'%(1/K,1/K,.75/K,4/K))
A=np.stack([V[:3,0],V[:3,1],V[:3,3]]); Ai=np.linalg.inv(A); rays=[Ai@np.array([a,b,1.]) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
R=pickle.load(open(D_+rec+'_draws.pkl','rb')); SM=[]; k=-1
for o in draws(m,(8,)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; continue
    if len(SM)==k: SM.append(vpm(o).astype(np.float64))
# boxes of the receivers (world coordinates): everything of the main view that is in the depth pass
B=[]; 
for o in main:
    if o.step!=12: continue
    I=indices(o); W=None if I is None else world(o,np.unique(I))
    if W is None: continue
    B.append(np.concatenate([W.min(0),W.max(0)])+np.tile(eye,2))
B=np.array(B,np.float64); print('receivers',len(B),'z range %.0f..%.0f'%(B[:,2].min(),B[:,5].max()))
def slab(d0,d1): return [eye+r*d for r in rays for d in (d0,d1)]                       # 8 corners (rays have forward part 1)
def clipz(P8,z0,z1):
    """corner points of the slab cut by z0 <= z <= z1: edges of the 6 faced body"""
    E=[(0,1),(2,3),(4,5),(6,7)]+[(2*i,2*((i+1)%4)) for i in range(4)]+[(2*i+1,2*((i+1)%4)+1) for i in range(4)]+[(2*i,2*((i+1)%4)+1) for i in range(4)]+[(2*i+1,2*((i+1)%4)) for i in range(4)]+[(0,4),(2,6),(1,5),(3,7)]
    O=[p for p in P8 if z0<=p[2]<=z1]
    for a,b in E:
        p,q=P8[a],P8[b]
        for z in (z0,z1):
            if (p[2]-z)*(q[2]-z)<0: O.append(p+(q-p)*(z-p[2])/(q[2]-p[2]))
    return O
T=lambda q:sum(r['idx'] for r in q)//3
def edges(H):
    E=[]
    for i in range(len(H)): p,q=H[i],H[(i+1)%len(H)]; d=q-p; l=np.hypot(*d); E.append((-d[1]/l,d[0]/l,-(-d[1]*p[0]+d[0]*p[1])/l))
    return E
def hit(b,E): return not any(all(a*x+B_*y+c_<-MG for x in (b[0],b[2]) for y in (b[1],b[3])) for a,B_,c_ in E)
for k,v in enumerate(SM):
    n=1024; xy=lambda P:np.column_stack([(np.asarray(P)@v[:3]+v[3])[:,0]*512+512,-(np.asarray(P)@v[:3]+v[3])[:,1]*512+512]); L=[r for r in R if r['map']==k and r.get('box') is not None]; d0,d1=((4.,1/K) if k==0 else (.75/K,4/K))
    on=lambda b:not(b[2]<0 or b[0]>n or b[3]<0 or b[1]>n); base=[r for r in L if on(r['box'])]
    print('map %d: draws %d tri %d, box touches the map: %d tri %d'%(k,len(L),T(L),len(base),T(base)))
    P8=slab(d0,d1); H1=hull(xy(P8)); S1=[r for r in base if hit(r['box'],edges(H1))]; print('  S1 slab %.0f..%.0f: %d draws %d tri'%(d0,d1,len(S1),T(S1)),np.round(H1).tolist())
    Pz=clipz(P8,B[:,2].min(),B[:,5].max()); H2=hull(xy(Pz)); S2=[r for r in base if hit(r['box'],edges(H2)) and hit(r['box'],edges(H1))]; print('  S2 with height range: %d draws %d tri'%(len(S2),T(S2)))
    # S3: grid
    G=8; g=np.zeros((n//G,n//G),bool); nb=0; pl=[]                                       # planes of the slab: depth and the four sides
    for b in B:
        C8=np.array([[b[3*i],b[3*j+1],b[3*l+2]] for i in (0,1) for j in (0,1) for l in (0,1)]); q=(C8-eye)@A.T   # x y w of the view
        w=q[:,2]
        if (w<d0).all() or (w>d1).all() or (q[:,0]>w).all() or (q[:,0]<-w).all() or (q[:,1]>w).all() or (q[:,1]<-w).all(): continue
        nb+=1; p=xy(C8); x0,y0,x1,y1=p[:,0].min()-MG,p[:,1].min()-MG,p[:,0].max()+MG,p[:,1].max()+MG; g[int(np.clip(y0//G,0,n//G)):int(np.clip(y1//G+1,0,n//G)),int(np.clip(x0//G,0,n//G)):int(np.clip(x1//G+1,0,n//G))]=1
    # cells outside of the slab polygon
    yy,xx=np.mgrid[0:n//G,0:n//G]*G; ins=np.ones_like(g)
    for a,b_,c_ in edges(H2): ins&=np.maximum.reduce([a*(xx+i)+b_*(yy+j)+c_ for i in (0,G) for j in (0,G)])>=-MG
    g&=ins; cs=np.pad(g.astype(int).cumsum(0).cumsum(1),((1,0),(1,0)))
    def ing(b): x0,y0,x1,y1=[int(np.clip(t,0,n-1))//G for t in b[:4]]; return cs[y1+1,x1+1]-cs[y0,x1+1]-cs[y1+1,x0]+cs[y0,x0]>0
    S3=[r for r in S2 if ing(r['box'])]; print('  S3 boxes of %d receivers (%.0f%% of the map marked): %d draws %d tri'%(nb,100*g.mean(),len(S3),T(S3)))
    rd=np.load(D_+'%s_read%d.npy'%(rec,k)) if __import__('os').path.exists(D_+'%s_read%d.npy'%(rec,k)) else None
    if rd is not None:
        cs=np.pad(rd.astype(int).cumsum(0).cumsum(1),((1,0),(1,0)))
        def ing2(b): x0,y0,x1,y1=[int(np.clip(t,0,n-1)) for t in b[:4]]; return cs[y1+1,x1+1]-cs[y0,x1+1]-cs[y1+1,x0]+cs[y0,x0]>0
        S4=[r for r in base if ing2(r['box'])]; print('  S4 box touches a texel read by a visible point (all depths, %.1f%%): %d draws %d tri'%(100*rd.mean(),len(S4),T(S4)))
    for nm,S in (('S1',S1),('S2',S2),('S3',S3)):
        ids={id(r) for r in S}; bad=[r for r in base if id(r) not in ids and r.get('read',0)>0]; print('  check %s: left out draws that own a texel near a visible point: %d'%(nm,len(bad)),[ (r['no'],r['read'],r['kind']) for r in bad[:4]])
