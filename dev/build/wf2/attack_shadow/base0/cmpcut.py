"""cmpcut.py old.bin new.bin list [rec]: compares the command list that the job wrote without and with the part "cut" (files of sim2). Walks both like the chip. For every draw: complete state (all registers and constants without the
index address). The new list may only (1) miss triangles, (2) miss whole draws. Every missing triangle is calculated again with the numbers of the commands, corner by corner in 32 bit like the chip and rounded to 1/4096 texel:
it must face away or hold no texel centre, also when the corners are moved by 'margin' (0.004 texel). Prints counts, violations and the smallest distances"""
import sys; sys.argv,A=['x'],sys.argv[1:]
sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import hashlib, numba as nb
import view as V_
class Mem:
    def __init__(s,f):
        s.P={}; d=open(f,'rb').read(); o=0; s.base=0x30000000; s.R=[]
        while o<len(d):
            a,n=struct.unpack_from('>2I',d,o); s.R.append((a,n,o+8)); o+=8+n
        s.d=d; s.big=[r for r in s.R if r[1]>=0x10000]
        for a,n,q in s.R:
            if n>=0x10000: continue
            b=d[q:q+n]
            if a&15 or n&15:
                x=a&~15
                while x<a+n:
                    c=bytearray(s.P[x] if x in s.P else V_.rd(x,16)); 
                    for i in range(16):
                        if a<=x+i<a+n: c[i]=b[x+i-a]
                    s.P[x]=bytes(c); x+=16
            else:
                for i in range(0,n,16): s.P[a+i]=b[i:i+16]
    def rd(s,a,n):
        for b,m,q in s.big:
            if b<=a and a+n<=b+m: return s.d[q+a-b:q+a-b+n]
        r=b''; x=a&~15
        while x<a+n: r+=s.P[x] if x in s.P else V_.rd(x,16); x+=16
        return r[a&15:(a&15)+n]
    def u(s,a):
        try: return struct.unpack('>I',s.rd(a,4))[0]
        except KeyError: return None
    def loc(s,a,n): return s.rd(a,n),0
def run(f,t):
    m=Mem(f); start=V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t+8); start+=0x200000 if (start+0x200000&~15) in m.P else 0; G={}; C={}; T=[]; D=[]; nw=0; end=None; prim=0; ns=0; seen=0
    for a,me,V in walk(m,start):
        if isinstance(me,str): end=(hex(a),me); break
        if a==start:
            seen+=1
            if seen>1: end=(hex(a),'START AGAIN'); break
        if me==0x20001: G[-1]=V[0]; continue
        ni=me>>16; me&=0xffff; nw+=1+len(V)
        if me==0x1efc:
            for i,v in enumerate(V[1:]): C[4*V[0]+i]=v
            continue
        for i,v in enumerate(V):
            r=me+(0 if ni else 4*i)
            if r==0x1824: f_,n=v&0xffffff,(v>>24)+1; T.append((G.get(0x181c,0)+2*f_,n)); continue
            if r==0x1808:
                if v: T=[]; prim=v
                else:
                    if T:
                        x0,n=T[0][0],sum(q[1] for q in T); assert all(T[k][0]+2*T[k][1]==T[k+1][0] for k in range(len(T)-1)),'batches do not follow each other'
                        h=hashlib.md5(repr((prim,sorted((k,x) for k,x in G.items() if k not in(0x181c,0x1714,0x1808,0x100)),sorted(C.items()))).encode()).hexdigest()
                        I=np.frombuffer(m.rd(0x30000000+(x0&0x7fffffff),2*n),'>u2').astype(np.int64) if G.get(0x1820,0)&15==1 else None
                        D.append((h,x0,n,I,G.get(0x1680,0),{k:C[k] for k in list(range(4*372,4*380))+list(range(4*392,4*393)) if k in C},G.get(0x183c,0),(G.get(0xa30),G.get(0xa34),G.get(0xa20),G.get(0xa24)),G.get(0x173c,0),G.get(-1,0),prim,G.get(0x1830),G.get(0x1834)))
                    T=[]
                continue
            G[r]=v
    return m,D,nw,end
F=np.float32; ff=lambda v: np.frombuffer(struct.pack('>I',v),'>f4')[0].astype(F)
def corners(d,u,shift=(0,0)):
    """texel positions of the corners u of a draw as the chip calculates them (32 bit steps, rounded to 1/4096)"""
    h,x0,n,I,po,C,cull,vp,base=d[:9]; P=np.frombuffer(V_.rd(0x30000000+(po&0x7fffffff)+8*(int(u.min())+base),8*int(u.max()-u.min()+1)),'>i2').reshape(-1,4)[u-u.min()].astype(F); c=lambda k: np.array([ff(C[4*k+i]) for i in range(4)],F)
    p=P[:,:3]*c(392)[3]+c(392)[:3]; W=(p[:,:1]*c(376)[:3]+c(379)[:3]); W=p[:,1:2]*c(377)[:3]+W; W=p[:,2:3]*c(378)[:3]+W; H=W[:,:1]*c(372)+c(375); H=W[:,1:2]*c(373)+H; H=W[:,2:3]*c(374)+H
    X=H[:,0]/H[:,3]*ff(vp[0])+ff(vp[2])+shift[0]; Y=H[:,1]/H[:,3]*ff(vp[1])+ff(vp[3])+shift[1]; return np.floor(X.astype(np.float64)*4096+.5)/4096,np.floor(Y.astype(np.float64)*4096+.5)/4096,H
@nb.njit(cache=True)
def check(X,Y,T,cull,m,out):
    """0: the triangle can give a texel (even if only with corners moved by m), 1 faces away, 2 no centre"""
    for t in range(T.shape[0]):
        a,b,c=T[t]; x0,y0,x1,y1,x2,y2=X[a],Y[a],X[b],Y[b],X[c],Y[c]; ux,uy,vx,vy=x1-x0,y1-y0,x2-x0,y2-y0; ar=ux*vy-vx*uy
        if cull and ar< -(2*m*(abs(ux)+abs(uy)+abs(vx)+abs(vy))+8*m*m): out[t]=1; continue
        if ar<0: x1,x2,y1,y2=x2,x1,y2,y1
        i0,i1=int(np.ceil(min(x0,x1,x2)-m-.5)),int(np.floor(max(x0,x1,x2)+m-.5)); j0,j1=int(np.ceil(min(y0,y1,y2)-m-.5)),int(np.floor(max(y0,y1,y2)+m-.5)); out[t]=2
        if (i1-i0+1)*(j1-j0+1)>4096: out[t]=0; continue
        A0,B0=-(y1-y0),x1-x0; A1,B1=-(y2-y1),x2-x1; A2,B2=-(y0-y2),x0-x2; m0,m1,m2=-m*(abs(A0)+abs(B0)),-m*(abs(A1)+abs(B1)),-m*(abs(A2)+abs(B2))
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                px,py=i+.5,j+.5
                if A0*(px-x0)+B0*(py-y0)>=m0 and A1*(px-x1)+B1*(py-y1)>=m1 and A2*(px-x2)+B2*(py-y2)>=m2: out[t]=0
@nb.njit(cache=True)
def checkp(H,T,cull,m,half,out):
    """lamps: H = x y w of the corners (clip space). The visible part (w >= 0.01) is cut out exactly, then every centre of the map (2 half)^2 is tested, edges moved out by m (more for corners far outside).  0 can give a texel, 1 away, 2 none"""
    px=np.zeros(4); py=np.zeros(4); n2=int(2*half)
    for t in range(T.shape[0]):
        k=0; far=0.
        for a in range(3):
            i,j=T[t,a],T[t,(a+1)%3]; wi,wj=H[i,2],H[j,2]
            if wi>=.01: px[k]=H[i,0]/wi*half+half; py[k]=-H[i,1]/wi*half+half; k+=1
            if (wi>=.01)!=(wj>=.01): f=(.01-wi)/(wj-wi); px[k]=(H[i,0]+f*(H[j,0]-H[i,0]))/.01*half+half; py[k]=-(H[i,1]+f*(H[j,1]-H[i,1]))/.01*half+half; k+=1
        out[t]=2
        if k<3: continue
        ar=0.; per=0.
        for a in range(k): b=(a+1)%k; ar+=px[a]*py[b]-px[b]*py[a]; per+=abs(px[b]-px[a])+abs(py[b]-py[a]); far=max(far,abs(px[a]),abs(py[a]))
        mm=m*(1+far/1024)
        if cull and ar< -(2*mm*per+16*mm*mm): out[t]=1; continue
        sg=1. if ar>=0 else -1.; i0=max(0,int(np.ceil(max(px[:k].min()-mm-.5,-10.)))); i1=min(n2-1,int(np.floor(min(px[:k].max()+mm-.5,1e6)))); j0=max(0,int(np.ceil(max(py[:k].min()-mm-.5,-10.)))); j1=min(n2-1,int(np.floor(min(py[:k].max()+mm-.5,1e6))))
        for y in range(j0,j1+1):
            for x in range(i0,i1+1):
                ok=True
                for a in range(k):
                    b=(a+1)%k; ux,uy=sg*(px[b]-px[a]),sg*(py[b]-py[a])
                    if ux*(y+.5-py[a])-uy*(x+.5-px[a])< -mm*(abs(ux)+abs(uy)): ok=False; break
                if ok: out[t]=0; break
            if out[t]==0: break
def compare(fa,fb,t,verbose=True):
    ma,a,wa,ea=run(fa,t); mb,b,wb,eb=run(fb,t); j=0; miss=[]; gone=0; bad=0; tri=[0,0]; sh=0
    for d in a:
        n=d[2]//3; tri[0]+=n
        if j<len(b) and b[j][0]==d[0]:
            e=b[j]
            if e[1]==d[1] and e[2]==d[2]: j+=1; tri[1]+=n; continue
            To,Tn=d[3].reshape(-1,3),e[3].reshape(-1,3); k=0; lost=[]                       # new list = old one with gaps
            ko=To[:,0]<<32|To[:,1]<<16|To[:,2]; kn=Tn[:,0]<<32|Tn[:,1]<<16|Tn[:,2]
            for i,x in enumerate(ko):
                if k<len(kn) and kn[k]==x: k+=1
                else: lost.append(i)
            if k==len(kn) and len(kn)<len(ko): j+=1; tri[1]+=len(kn); miss.append((d,To[lost])); sh+=1; continue
        gone+=1; miss.append((d,d[3].reshape(-1,3)))                                      # the whole draw is missing
    if j!=len(b): print('NOT EQUAL: draw %d of %d of the new list fits nothing'%(j,len(b))); return False
    away=no=0; 
    for d,T in miss: assert d[10]==5 and (not d[6] or (d[11],d[12])==(0x405,0x900)),(d[10:13],d[6])      # triangle lists, back sides are left out, clockwise = front
    for d,T in miss:
        u,inv=np.unique(T,return_inverse=True); X,Y,H=corners(d,u); out=np.zeros(len(T),np.int64); lamp=not np.allclose(H[:,3],1); HH=H[:,[0,1,3]].astype(np.float64)
        for m in (0.,.004):
            if lamp: checkp(HH,inv.reshape(-1,3).astype(np.int64),1 if d[6] else 0,m,float(ff(d[7][0])),out)
            else: check(X,Y,inv.reshape(-1,3).astype(np.int64),1 if d[6] else 0,m,out)
            bad+=int((out==0).sum()); away+=int((out==1).sum()) if m else 0; no+=int((out==2).sum()) if m else 0
    print(('LAMP ' if t>24 else '')+'list %d: draws %d -> %d (%d shortened, %d gone), triangles %d -> %d, words %d -> %d; missing: %d turned away, %d without a texel centre, %d VIOLATIONS; end %s %s'%(t,len(a),len(b),sh,gone,tri[0],tri[1],wa,wb,away,no,bad,ea,eb)); return bad==0 and ea[1]==eb[1]
if __name__=='__main__': sys.exit(0 if compare(A[0],A[1],int(A[2])) else 1)
