"""bake.py rec [delta]: casters of the two sun maps with fixed lists: a triangle of a fixed model is left out when it faces away from the sun or holds no texel centre, both with a safety margin of delta texels in each vertex.
The grid of the maps is fixed in the world (whole texels), so such a list stays right for the whole match. Counts and sizes per map and kind"""
import sys,pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import numba as nb, collections
D_='@BO3@/build/wf2/shadow/'
@nb.njit(cache=True)
def keep(X,Y,T,d,cull,out):
    """out: 0 stays, 1 faces away, 2 no texel centre, 3 same corner twice"""
    for t in range(T.shape[0]):
        a,b,c=T[t]
        if a==b or b==c or a==c: out[t]=3; continue
        x0,y0,x1,y1,x2,y2=X[a],Y[a],X[b],Y[b],X[c],Y[c]; ux,uy,vx,vy=x1-x0,y1-y0,x2-x0,y2-y0; ar=ux*vy-vx*uy
        if cull and ar< -(2*d*(abs(ux)+abs(uy)+abs(vx)+abs(vy))+8*d*d): out[t]=1; continue
        if ar<0: x1,x2,y1,y2=x2,x1,y2,y1
        i0,i1=int(np.ceil(min(x0,x1,x2)-d-.5)),int(np.floor(max(x0,x1,x2)+d-.5)); j0,j1=int(np.ceil(min(y0,y1,y2)-d-.5)),int(np.floor(max(y0,y1,y2)+d-.5))
        if i1<i0 or j1<j0: out[t]=2; continue
        if (i1-i0+1)*(j1-j0+1)>16: out[t]=0; continue
        A0,B0=-(y1-y0),x1-x0; A1,B1=-(y2-y1),x2-x1; A2,B2=-(y0-y2),x0-x2; m0,m1,m2=-d*(abs(A0)+abs(B0)),-d*(abs(A1)+abs(B1)),-d*(abs(A2)+abs(B2)); hit=False
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                px,py=i+.5,j+.5
                if A0*(px-x0)+B0*(py-y0)>=m0 and A1*(px-x1)+B1*(py-y1)>=m1 and A2*(px-x2)+B2*(py-y2)>=m2: hit=True; break
            if hit: break
        out[t]=0 if hit else 2
def texpos(o,u):
    """map positions in texels, fixed in the world (without the translation of the window), double precision"""
    W=world(o,u); return None if W is None else (lambda v,g,W:(W@v[:3,0]*f32(g[0xa30]),W@v[:3,1]*f32(g[0xa34])))(vpm(o).astype(np.float64),o.G,W.astype(np.float64)[:,:3])
if __name__=='__main__':
    rec=sys.argv[1]; d=float(sys.argv[2]) if len(sys.argv)>2 else 1/16+.01; m=M(rec); R=pickle.load(open(D_+rec+'_draws.pkl','rb')); O=[o for o in draws(m,(8,)) if not isinstance(o,tuple) and o.prim]; S=collections.defaultdict(lambda: np.zeros(9,np.int64)); H=[]
    for o,r in zip(O,R):
        I=indices(o); k=(r['map'],r.get('kind'))
        if I is None or 'figure' in str(k[1]): continue
        u,inv=np.unique(I,return_inverse=True); q=texpos(o,u)
        if q is None: continue
        T=inv.reshape(-1,3).astype(np.int64); out=np.zeros(len(T),np.int64); keep(q[0],q[1],T,d,1 if o.G.get(0x183c) else 0,out); c=np.bincount(out,minlength=4); S[k]+=np.array([1,len(T),c[1],c[2],c[3],c[0],c[0]==0,len(u),len(np.unique(T[out==0]))]); H.append((k,len(T),int(c[0])))
        r['bake']=int(c[0])
    print(rec,'margin %.4f texels'%d); print('map kind: draws triangles | away, no centre, double corner -> left | draws that disappear | corners before -> after')
    for k in sorted(S,key=str): s=S[k]; print(k[0],'%-12s %5d %7d | %6d %6d %5d -> %6d | %4d | %6d -> %6d'%((k[1],)+tuple(s)))
    q=[(a,b) for k,a,b in H if k==(1,'model')]; q.sort(key=lambda z:-(z[0]-z[1])); a=np.array(q); t=np.cumsum(a[:,0]-a[:,1]); print('far map, fixed models: triangles saved by the n best draws:',{n:int(t[min(n,len(t))-1]) for n in (50,100,200,400,600,800,1000,1421)}); s=a[:,1]*6; print('list bytes, rounded to 16 / 64 / 128:',[int(((s+g-1)//g*g).sum()) for g in (16,64,128)],'largest list',int(a[:,1].max()),'triangles')
    pickle.dump(R,open(D_+rec+'_draws.pkl','wb'))
