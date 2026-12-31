"""tricull.py rec steps...: what would it bring if the SPE job that writes the drawing commands left out every triangle that cannot give a pixel (faces away, outside of the picture, holds no pixel centre)?
Per step: draws, triangles, facing away, outside, no pixel centre, left; corners the chip transforms (queue of 24) before and after; draws that disappear"""
import sys; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/mem']; from sm import *; from vcache import fifo; import numba as nb, collections
rec=sys.argv[1]; ST=tuple(int(x) for x in sys.argv[2:]) or (15,); m=M(rec)
@nb.njit(cache=True)
def classify(X,Y,B,T,x0,y0,x1,y1,cull,out):
    """0 left, 1 away, 2 outside, 3 no centre; B = vertex behind the near plane -> the triangle stays"""
    for t in range(T.shape[0]):
        a,b,c=T[t]
        if B[a] or B[b] or B[c]: out[t]=2 if B[a] and B[b] and B[c] else 0; continue
        q=np.array([X[a],Y[a],X[b],Y[b],X[c],Y[c]]); q=np.floor(q*16+.5)/16
        ar=(q[2]-q[0])*(q[5]-q[1])-(q[4]-q[0])*(q[3]-q[1])
        if ar==0 or (cull and ar<0): out[t]=1; continue
        mx,Mx=min(q[0],q[2],q[4]),max(q[0],q[2],q[4]); my,My=min(q[1],q[3],q[5]),max(q[1],q[3],q[5])
        if Mx<=x0 or mx>=x1 or My<=y0 or my>=y1: out[t]=2; continue
        if ar<0: q[2],q[4]=q[4],q[2]; q[3],q[5]=q[5],q[3]
        i0,i1=int(np.ceil(mx-.5)),int(np.floor(Mx-.5)); j0,j1=int(np.ceil(my-.5)),int(np.floor(My-.5)); hit=False
        if (i1-i0+1)*(j1-j0+1)>64: out[t]=0; continue
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                px,py=i+.5,j+.5
                if (q[2]-q[0])*(py-q[1])-(px-q[0])*(q[3]-q[1])>=0 and (q[4]-q[2])*(py-q[3])-(px-q[2])*(q[5]-q[3])>=0 and (q[0]-q[4])*(py-q[5])-(px-q[4])*(q[1]-q[5])>=0: hit=True; break
            if hit: break
        out[t]=0 if hit else 3
S=collections.defaultdict(lambda: np.zeros(12,np.int64))
for o in draws(m,ST):
    if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
    s=S[o.step]; I=indices(o)
    if I is None: s[9]+=1; continue
    u,inv=np.unique(I,return_inverse=True); W=world(o,u)
    if W is None: s[9]+=1; continue
    g=o.G; P=clip(o,W).astype(np.float64); w=P[:,3]; bad=(w<=1e-4)|(P[:,2]>w); w=np.where(w<=1e-4,1e-4,w); X=P[:,0]/w*f32(g[0xa30])+f32(g[0xa20]); Y=P[:,1]/w*f32(g[0xa34])+f32(g[0xa24]); T=inv.reshape(-1,3).astype(np.int64); r=np.zeros(len(T),np.int64)
    sx,sy=g[0x8c0],g[0x8c4]; classify(X,Y,bad,T,float(sx&0xffff),float(sy&0xffff),float((sx&0xffff)+(sx>>16)),float((sy&0xffff)+(sy>>16)),1 if g.get(0x183c) else 0,r); c=np.bincount(r,minlength=4)
    s[0]+=1; s[1]+=len(T); s[2]+=c[1]; s[3]+=c[2]; s[4]+=c[3]; s[5]+=c[0]; J=inv.astype(np.int64).reshape(-1); s[6]+=fifo(J,24); K=T[r==0].reshape(-1); s[7]+=fifo(K,24) if len(K) else 0; s[8]+=not len(K); s[10]+=len(u); s[11]+=len(np.unique(K))
print(rec,'step: draws (disappear) triangles | away, outside, no pixel centre -> left | transforms before -> after (%%) | different corners before -> after; not in memory')
for k in sorted(S): s=S[k]; print('  %2d: %4d (%3d) %6d | %5d %5d %5d -> %5d | %6d -> %6d (-%.0f %%) | %6d -> %6d ; %d'%(k,s[0],s[8],s[1],s[2],s[3],s[4],s[5],s[6],s[7],100*(1-s[7]/max(1,s[6])),s[10],s[11],s[9]))
