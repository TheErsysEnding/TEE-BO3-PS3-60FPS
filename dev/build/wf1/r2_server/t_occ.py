"""t_occ.py seed trials snap: 3ee3a8 (planes of the view + big hiding shapes) original against part occ: random cameras, the shapes of the map and random ones; all memory that the call changed is compared"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, mk, struct, random, math, collections, time
seed,trials,snap=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; R=random.Random(seed); X,Y,size=mk.patch('occ',0xd40600); m=sv.mk(snap,who='main',extra=X)
A={}
def cap(m): A.setdefault('a',(m.regs.r[3]&0xffffffff,m.regs.r[4]&0xffffffff,m.read(m.regs.r[3]&0xffffffff,0x200))); return 'original'
h=m.hook(0x3ee3a8,py=cap,log=False); m.call(0x1e4de4,limit=10**8,check=False); m.unhook(0x3ee3a8); m.reset(); vp,r4,V0=A['a']; print('view %x r4 %x'%(vp,r4)); V=list(struct.unpack('>128f',V0)); 
print('org',V[64:67],'axis',V[68:71]); W=m.r32(0xe0b890); L=m.r32(W+1000); N=m.r32(W+996); OCC=[struct.unpack('>5I12f',m.read(L+68*i,68)) for i in range(N)]
FREE=0x0a000000; assert not m.mapped(FREE); m.map(FREE,0x10000); m.keep()
old=struct.pack('>I',mk.oldword(0x3ee718)); new=[b for a,b in X if a==0x3ee718][0]
def mul(a,b): return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
M0=[V[i*4:i*4+4] for i in range(16)]                                     # rows of the four matrices at +0 +64 +128 +192
def rot(y,p,r):
    cy,sy,cp,sp,cr,sr=math.cos(y),math.sin(y),math.cos(p),math.sin(p),math.cos(r),math.sin(r)
    A=[[cy,sy,0,0],[-sy,cy,0,0],[0,0,1,0],[0,0,0,1]]; B=[[cp,0,sp,0],[0,1,0,0],[-sp,0,cp,0],[0,0,0,1]]; C=[[1,0,0,0],[0,cr,sr,0],[0,-sr,cr,0],[0,0,0,1]]; return mul(mul(A,B),C)
def camera():
    """a rigid move of the world: new view projection = move * old one (row vectors), eye and axes moved back"""
    o=OCC[R.randrange(N)]; c=[sum(o[5+3*k+i] for k in range(4))/4 for i in range(3)]
    if R.random()<.15: E=[R.uniform(-30000,30000) for _ in range(3)]
    elif R.random()<.2: k=R.randrange(4); E=[o[5+3*k+i]+R.uniform(-3,3) for i in range(3)]
    else: E=[c[i]+R.uniform(-1500,1500)*(1 if i<2 else .4) for i in range(3)]
    if R.random()<.2: E=V[64:67]
    Q=rot(R.uniform(-math.pi,math.pi),R.uniform(-1.4,1.4),R.choice([0,0,0,R.uniform(-3,3)])); f0=V[64:67]
    # world' p' -> p = (p'-E)*Q + f0
    T=[Q[i][:3]+[0] for i in range(3)]+[[f0[j]-sum(E[k]*Q[k][j] for k in range(3)) for j in range(3)]+[1]]; v=list(V)
    VP=mul(T,M0[8:12])
    for i in range(4): v[32+4*i:36+4*i]=VP[i]
    v[64:67]=E
    for a in range(3): x=V[68+3*a:71+3*a]; v[68+3*a:71+3*a]=[sum(x[j]*Q[i][j] for j in range(3)) for i in range(3)]
    return struct.pack('>128f',*v),E
def shapes(E,F):
    n=R.choice([N,N,N,3,20,64,65,70,110,200]); O=[]; front=R.random()<.3
    for i in range(n):
        k=R.random(); o=list(OCC[R.randrange(N)]); s=R.choice([30,200,1500])
        if n>N or k<.5:
            c=[E[j]+R.uniform(-1500,1500) for j in range(3)]
            if front: z=R.uniform(50,4000); c=[E[j]+z*F[j]+R.uniform(-.3,.3)*z for j in range(3)]
            a=[R.uniform(-s,s) for _ in range(3)]; b=[R.uniform(-s,s) for _ in range(3)]
            if k<.05: b=[2*x for x in a]
            if k<.02: a=[0,0,0]
            Pp=[c,[c[j]+a[j] for j in range(3)],[c[j]+a[j]+b[j] for j in range(3)],[c[j]+b[j] for j in range(3)]]
            if k>.4: Pp=[[x+R.uniform(-5,5) for x in q] for q in Pp]
            if .3<k<.33: Pp[R.randrange(4)]=list(E)
            o[5:]=[x for q in Pp for x in q]
        o[0]=R.choice([1,1,1,1,1,1,3,0,2]); O.append(struct.pack('>5I12f',*o))
    return n,b''.join(O)
C=collections.Counter(); bad=0; t0=time.time(); I=[0,0]
for t in range(trials):
    v,E=camera(); n,O=shapes(E,struct.unpack('>3f',v[272:284])); use=R.random()<.8
    if R.random()<.03: x=bytearray(O); p=68*R.randrange(n)+20+4*R.randrange(12); x[p:p+4]=R.choice([b'\x7f\x80\0\0',b'\xff\x80\0\0',b'\x7f\xc0\0\0',b'\0\0\0\1',b'\x80\0\0\0']); O=bytes(x)
    res=[]
    for w in (old,new):
        m.write(0x3ee718,w); m.write(FREE,v); m.write(FREE+0x1000,O); m.w32(W+996,n,FREE+0x1000); m.w32(0x1973280,R.randrange(1) ); m.w32(0x1967940+68,0x3f800000)
        if not use: m.write(0x19679b8,bytes(4))                           # +120: near distance (0 = near plane not used)
        r=m.call(0x3ee3a8,FREE,r4,limit=10**7); d={}
        for a,o_,n_ in m.changed():
            for i,c in enumerate(n_): d[a+i]=c
        res.append((d,r.stop,r.n,m.r32(0x1973280),m.read(0x1971e30,65*80+16),m.r32(0x1967940+72,8))); m.reset()
    a,b=res; I[0]+=a[2]; I[1]+=b[2]; C['kept %d'%(a[3]//16*16)]+=1; C['near' if use else 'no near']+=1; C['stop '+a[1]]+=1
    da={k:v for k,v in a[0].items() if k!=0x3ee718}; db={k:v for k,v in b[0].items() if k!=0x3ee718}
    x=[k for k in set(da)|set(db) if da.get(k)!=db.get(k) and not 0x3ee718<=k<0x3ee71c]
    if a[3]!=b[3] or a[4]!=b[4] or x or a[1]!=b[1]:
        bad+=1
        if bad<6: print('trial',t,'n',n,'count',a[3],b[3],'stop',a[1],b[1],'different',len(x),['%x'%k for k in sorted(x)[:8]])
print(snap,'trials',trials,'different',bad,dict(C),'instructions old %d new %d'%(I[0]/trials,I[1]/trials),'%.0f s'%(time.time()-t0))
