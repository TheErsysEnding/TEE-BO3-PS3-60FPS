"""t_integ.py [turns]: the REAL drawing loop of the game (3c0930: material, pass, 3df310 with everything it calls) in the interpreter over all particle clouds of the snapshot 'fire', with the camera of the 3D picture set by the game's own function (4291c8).
Reads the finished commands like the chip: constants, vertex arrays, index list.  Checks with exactly these numbers: every drop that touches the picture is drawn, once with the part and once without; all other commands the same."""
import sys, struct, collections; A=sys.argv[1:]; sys.argv=['x','0']; sys.path[:0]=['@BO3@/build/wf2/fx/pc/cl']
from t_cloud import *; m.unhook(0x424890) if hasattr(m,'unhook') else None
E=0x195b7f0; Q=0x195ae70; FE=0x1997400; VIEW=0x1b7ef40; Z=0x41000000; f32=lambda v: struct.unpack('>f',struct.pack('>I',v&0xffffffff))[0]
def fresh():
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/fire'); m.write(AT,code); m.map(Z,0x100000)
    if not m.mapped(DST,6144): m.map(0x32b70000,0x10000)
    assert m.r32(0x3df5d8)==0x480452b9; m.w32(0x3df5d8,0x48000001|(sym['.cld_draw']-0x3df5d8)&0x3fffffc); m.call(sym['.cld_live'],DST); m.keep(); return m
def keys(m):
    MI={}
    for i in range(4096):
        p=m.r32(0x1975580+4*i)
        if 0x137da40<=p<0x13a6000: MI[i]=p
    mats=set()
    for i,p in MI.items():
        ts=m.r32(p+24)
        if ts:
            for t in (2,3,4):
                te=m.r32(ts+12+4*t)
                if te and 0x13a0000<=m.r32(te+12)<0x13d0000 and m.r32(m.r32(te+12)+8) in (0x0d39730,0x23d6120,0x301cab0,0x34bc440): mats.add(i)
    K=set()
    for a in range(FE,FE+0xf0000,0x10000):
        d=np.frombuffer(m.read(a,0x10000),'>u8'); s=d[(d>>np.uint64(52)&np.uint64(15))==11]
        for k in s:
            k=int(k)
            if (k>>32&0xfff) in mats and (k&0xffff)<64: K.add(k)
    return sorted(K),MI
def run(m,K,sw,view=None):
    m.reset(); m.w32(WK,sw); CX,LS,KY,CB=Z,Z+0x100,Z+0x400,Z+0x10000; m.write(CX,struct.pack('>4I',CB,CB+0xe0000,CB,0)); m.write(KY,b''.join(struct.pack('>Q',k) for k in K)); m.write(LS,bytes(64)); m.write(LS,struct.pack('>4I',KY,len(K),255,0))
    v=Z+0x800; m.write(v,view if view is not None else m.read(VIEW,0x180)); m.w32(E+7208,v); m.w32(E+7252,0); m.w32(E+6248,FE); m.w32(Q+160,CX); r=m.call(0x3c0930,(E<<32)|Q,0,LS); assert r.stop=='ret' and not r.abi,(r.stop,r.abi); n=(m.r32(CX+8)-CB)//4; return np.frombuffer(m.read(CB,4*n),'>u4').astype(np.int64).tolist(),r
def parse(m,w):
    """[(vertex program, constants, arrays, numbers)] of all draws + the other commands"""
    C=np.zeros((512,4),np.float32); R={}; D=[]; O=[]; i=0; cur=0; vp=[]; ix=[]
    while i<len(w):
        h=w[i]
        if h==0: i+=1; continue
        if h&3==2: O.append(('call',h&~3)); i+=1; continue                   # vertex program block
        if h&0xe0000003==0x20000000: assert (h&0x1ffffffc)+0x30000000==Z+0x10000+4*i,'jump to another place'; O.append(('wait',0)); i+=1; continue      # jump to itself: the chip waits here for the finished pixel program
        assert not h&3,(i,hex(h)); c=h>>18&0x7ff; me=h&0xfffc; ni=h>>30&1; V=w[i+1:i+1+c]; i+=1+c
        for k,v in enumerate(V):
            x=me if ni else me+4*k
            if x==0x1efc: cur=v
            elif 0x1f00<=x<0x1f80: q=cur*4+((x-0x1f00)>>2); C[q>>2,q&3]=f32(v)
            elif x==0x1808:
                if v: ix=[]
                else: D.append((dict(R),C.copy(),list(ix)))
            elif x==0x1824: ix+=range(v&0xffffff,(v&0xffffff)+(v>>24)+1)
            else: R[x]=v
            if x not in (0x1824,0x1680): O.append((x,v))
    if D: assert R[0x1680]==posb,'the place of the drops is not put back'
    return D,O
if __name__=='__main__':
    m=fresh(); K,MI=keys(m); print('clouds in the lists of the snapshot',len(K),[('%x'%k,'material %x'%MI[k>>32&0xfff],'cloud',k&0xffff) for k in K][:6])
    turns=int(A[0]) if A else 40; rng=np.random.default_rng(2); tot=[0,0,0,0]; base=np.frombuffer(m.read(VIEW,0x180),'>f4').astype(np.float64)
    for t in range(turns+1):
        view=None
        if t:                               # another direction and place of the camera: view, view x projection, eye, axes as the game writes them
            a,b=rng.uniform(-3.15,3.15),rng.uniform(-1.4,1.4); cy,sy,cp,sp=np.cos(a),np.sin(a),np.cos(b),np.sin(b); fw=np.array([cp*cy,cp*sy,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); eye=base[0x100//4:0x100//4+3]+rng.uniform(-900,900,3)*(t%3); M=np.zeros((4,4)); M[:3,0]=rt; M[:3,1]=up; M[:3,2]=fw; M[3,:3]=[-eye@rt,-eye@up,-eye@fw]; M[3,3]=1
            P=base[16:32].reshape(4,4); x=base.copy(); x[0:16]=M.ravel(); x[32:48]=(M@P).ravel(); x[64:67]=eye; x[60:63]=fw; x[72:75]=-rt; x[76:79]=up; view=x.astype('>f4').tobytes(); view=view[:0xc0]+np.linalg.inv(M@P).astype('>f4').tobytes()+view[0x100:]
        w1,r1=run(m,K,1,view); W0=[m.r32(WK+4*i) for i in range(12)]; w0,r0=run(m,K,0,view); W1=[m.r32(WK+4*i) for i in range(12)]; D1,O1=parse(m,w1); D0,O0=parse(m,w0)
        full=[d for d in D1]; assert all(len(d[2])==6144 and sorted(set(d[2]))==list(range(6144)) for d in full),len(full)
        assert W1[4]==len(K) and W1[6]==0 and W0[4]==0 and W0[6]==len(K),(W0,W1); j=0; raw=np.frombuffer(m.read(BUF+16,6144),'>i2').reshape(-1,3); pos=(2*raw.astype(float)+1)/65535; cp_=(2*np.frombuffer(m.read(DST,6144),'>i2').reshape(-1,3).astype(float)+1)/65535
        for R,C,ix in full:
            vis=visible(C,pos)
            # the same cloud in the other run: same constants, may be missing completely when no drop is inside
            if j<len(D0) and (D0[j][1]==C).all():
                R0,_,i0=D0[j]; j+=1; assert R0[0x1680]==((DST-0x30000000)|0x80000000) and R[0x1680]==posb and R0[0x181c]==R[0x181c]; I=np.frombuffer(m.read(0x30000000+(R[0x181c]&0x7fffffff),12288),'>u2').astype(int)[np.array(i0)].reshape(-1,6); g=np.zeros(1024,bool); g[LF[np.argsort(PERM)][I[:,0]//4]]=1; assert len(I)==g.sum()
            else: g=np.zeros(1024,bool)
            assert not (vis&~g).any(),('turn',t,'missing',(vis&~g).sum()); tot[0]+=1; tot[1]+=vis.sum(); tot[2]+=g.sum(); tot[3]+=not g.any()
        assert j==len(D0),(j,len(D0))
        f=lambda O: [q for q in O if q[0] not in (0x1808,0x1714,0x181c,0x1820)]; assert f(O1)==f(O0),'other commands differ'
        if t==0: print('camera of the picture: draws',len(D1),'->',len(D0),'words',len(w1),'->',len(w0),'instructions',r1.n,'->',r0.n,'drops inside',tot[1],'drawn',tot[2],'of',1024*len(D1),'| vertex program place',hex(m.r32(Q+1160)),'counters',W1)
    print('all',turns+1,'cameras: clouds',tot[0],'drops inside',tot[1],'drawn',tot[2],'= %.1f %%'%(100*tot[2]/1024/tot[0]),'clouds without a drop',tot[3],'missing 0, all other commands the same')
