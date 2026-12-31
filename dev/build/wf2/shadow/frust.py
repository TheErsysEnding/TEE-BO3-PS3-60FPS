"""frust.py rec: which shadow draws cannot reach the visible volume? The view pyramid (eye, 4 edge rays, unlimited) is projected into the shadow map: convex polygon. A caster matters only if its texels touch the polygon.
Second test: depth. A caster behind (farther from the light than) every point of the pyramid at its texels cannot shade anything visible."""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; MG=float(sys.argv[2]) if len(sys.argv)>2 else 6; m=M(rec)
cf=lambda o:np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4).astype(np.float64)
o=[o for o in draws(m,(12,)) if not isinstance(o,tuple) and o.prim and not skinned(o)][0]; c=cf(o); eye=-c[379,:3]; V=c[372:376]          # x = X*sx, w = forward
fx,fy,fw=V[:3,0],V[:3,1],V[:3,3]; A=np.stack([fx,fy,fw]); Ai=np.linalg.inv(A); rays=[Ai@np.array([a,b,1.]) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]; print('eye',eye,'forward',fw)
R=pickle.load(open(D_+rec+'_draws.pkl','rb')); SM=[]; k=-1; WV=[]
for o in draws(m,(8,9)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; SM.append(None); continue
    if SM[k] is None: SM[k]=vpm(o).astype(np.float64)
    I=indices(o); W=None
    if I is not None: W=world(o,np.unique(I))
    WV.append((k,None if W is None else W.astype(np.float64)))
def hull(P):
    P=sorted(map(tuple,P)); 
    def half(P):
        h=[]
        for p in P:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h
    a,b=half(P),half(P[::-1]); return np.array(a[:-1]+b[:-1])
T=lambda q:sum(r['idx'] for r in q)//3
for k,v in enumerate(SM):
    n=1024 if k<2 else 512; pr=lambda W:np.column_stack([W@v[:3]+v[3]]); L=[(j,r) for j,r in enumerate(R) if r['map']==k]
    # pyramid points: eye and far points; perspective maps (lamps): clip the pyramid against w>small by sampling
    P=np.concatenate([[eye]]+[[eye+r*t for t in (16,64,256,1024,4096,16384)] for r in rays]); h=pr(P); w=h[:,3]
    if k<2: H=hull(np.column_stack([h[:,0]/w*n/2+n/2,-h[:,1]/w*n/2+n/2]))
    else: H=None
    area=None; out=[]; inside=[]
    if H is not None:
        # clip polygon with the map square to get its area
        def cut(P,a,b,c):
            O=[]
            for i in range(len(P)):
                p,q=P[i],P[(i+1)%len(P)]; d,e=a*p[0]+b*p[1]+c,a*q[0]+b*q[1]+c
                if d>=0: O.append(p)
                if (d>=0)!=(e>=0): t=d/(d-e); O.append(p+(q-p)*t)
            return np.array(O)
        Q=H
        for a,b,c in ((1,0,0),(-1,0,n),(0,1,0),(0,-1,n)): Q=cut(Q,a,b,c) if len(Q) else Q
        area=abs(sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q))))/2/n/n if len(Q) else 0
        E=[]; N=len(H)
        for i in range(N): p,q=H[i],H[(i+1)%N]; d=q-p; l=np.hypot(*d); E.append((-d[1]/l,d[0]/l,-(-d[1]*p[0]+d[0]*p[1])/l))     # inside = positive
        for j,r in L:
            W=WV[j][1]
            if W is None: inside.append((j,r)); continue
            h=pr(W); X=h[:,0]/h[:,3]*n/2+n/2; Y=-h[:,1]/h[:,3]*n/2+n/2; bx=(X.min(),Y.min(),X.max(),Y.max()); o_=any(all(a*x+b*y+c<-MG for x in (bx[0],bx[2]) for y in (bx[1],bx[3])) for a,b,c in E); off=bx[2]<0 or bx[0]>n or bx[3]<0 or bx[1]>n
            r['fr']=0 if o_ or off else 1; (out if o_ or off else inside).append((j,r)); r['off']=off
        print('map %d: view pyramid covers %.0f%% of the map; draws %d tri %d; box outside of the map: %d tri %d; outside of map or pyramid: %d draws, %d tri; left %d draws %d tri'%(k,100*area,len(L),T([r for j,r in L]),sum(1 for j,r in L if r.get('off')),T([r for j,r in L if r.get('off')]),len(out),T([r for j,r in out]),len(inside),T([r for j,r in inside])))
        print('   polygon',np.round(Q).tolist()); print('   check: outside draws that own a texel read by visible points:',sum(1 for j,r in out if r.get('read',0)>0))
pickle.dump(R,open(D_+rec+'_draws.pkl','wb'))
