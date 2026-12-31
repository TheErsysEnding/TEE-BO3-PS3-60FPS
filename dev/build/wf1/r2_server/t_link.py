"""t_link.py seed steps snap [n per compare]: relinks of random entities with random changes, original against link in two machines with the same memory; all memory compared.
Also other changes in between: unlink (5eeaf4), contents changed without a new link, objects' flags; so the tree grows, divides and shrinks like in the game."""
import sys, random, struct, collections; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, mk
seed,steps,snap=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; R=random.Random(seed)
X,Y,size=mk.patch('link',0xd40000); C=collections.Counter()
a=sv.mk(snap,clean=1); b=sv.mk(snap,clean=1,extra=X)
E0=0x17bb2e8; f=lambda x:struct.pack('>f',x); F=lambda m,x,n=1:struct.unpack('>%df'%n,m.read(x,4*n))
N=[n for n in range(1024) if a.r32(E0+848*n)==n and (a.read(E0+848*n+466,1)[0] or a.r32(E0+848*n+404))]; print(len(N),'entities with a link or contents')
mins,maxs=F(a,0x212d000,3),F(a,0x212d000+12,3); print('world',mins,maxs)
KIND=[18,18,18,6,6,23,15,1,28,71]; CONT=[0x8000,0x2081,0x2080,0,0x410000,0x20432280,0x2000000,0x4002000,0x60200000,0x800000,0x808000,0x2008001,1,0xffffffff]
st={'way':None}
hk=lambda k:(lambda m:(C.update([k]),'original')[1])
b.hook(Y['rl_old'],py=hk('old way')); b.hook(0x5a452c,py=hk('tree walk')); b.hook(0x5a3dfc,py=hk('divide')); b.hook(0x5a4320,py=hk('taken out'))
def both(fn,*q): 
    ra=a.call(fn,*q,check=False,limit=10**6); rb=b.call(fn,*q,check=False,limit=10**6); return ra,rb
def w(x,d): a.write(x,d); b.write(x,d)
def diff():
    A={}; B={}
    for M,m in ((A,a),(B,b)):
        for x,o,n in m.changed():
            for i,c in enumerate(n): M[x+i]=c
    d=[]
    for x in set(A)|set(B):
        u=A[x] if x in A else a.read(x,1)[0]; v=B[x] if x in B else b.read(x,1)[0]
        if u!=v: d.append(x)
    return sorted(d)
bad=0; last=[]
for i in range(steps):
    n=R.choice(N); e=E0+848*n; p=R.random(); o=list(F(a,e+432,3)); what='same'
    if p<.35: pass
    elif p<.55: w(e+432,struct.pack('>3f',*[v+R.uniform(-1,1)*R.choice([.01,1,10,60]) for v in o])); what='moved'
    elif p<.62: w(e+432,struct.pack('>3f',*[R.uniform(max(l,-9000),min(h,9000)) for l,h in zip(mins,maxs)])); what='far'
    elif p<.70: w(e+444,struct.pack('>3f',*[R.choice([0.,-0.,90.,89.9995,90.0004,180.00001,R.uniform(-360,360),R.uniform(-2,2),-0.5,.5,R.randrange(-360,360)+R.uniform(-.0012,.0012)]) for _ in range(3)])); what='angles'
    elif p<.78: w(e+380,struct.pack('>6f',*([-R.uniform(0,60) for _ in range(3)]+[R.uniform(0,300) for _ in range(3)]))); what='size'
    elif p<.84: w(e+404,struct.pack('>I',R.choice(CONT))); what='contents'
    elif p<.88: w(e+359,bytes([R.choice(KIND)])); what='kind'
    elif p<.91: w(e+464,struct.pack('>H',R.choice([0,2,4,6,0x100]))); what='flags'
    elif p<.94: w(e+476,struct.pack('>3I',R.choice([0,1]),R.getrandbits(32),R.choice([0,0,1]))); what='way of the box'
    elif p<.96: w(e+444,struct.pack('>3f',*[R.choice([1e7,-3e6,float('nan'),float('inf'),1048576.,1048575.6]) for _ in range(3)])); what='bad angles'
    elif p<.97: w(e+432,struct.pack('>3f',*[R.choice([2e6,float('nan'),0.,-0.,1e-30]) for _ in range(3)])); what='bad origin'
    elif p<.985: both(0x5eeaf4,e); what='unlink'
    if p>=.94 and p<.97 and R.random()<.7: # repaired soon again
        ra,rb=both(0x5eec80,e); w(e+444,struct.pack('>3f',0,R.uniform(-180,180),0)); w(e+432,struct.pack('>3f',*[R.uniform(-1500,1500) for _ in range(3)]))
    if R.random()<.05: # contents changed without a link: only the next one brings it into the tree
        k=R.choice(N); w(E0+848*k+404,struct.pack('>I',R.choice(CONT)))
    C[what]+=1; last.append((i,n,what)); 
    ra,rb=both(0x5eec80,e)
    if ra.stop!=rb.stop or (i%25==24 or i==steps-1):
        d=diff()
        if d or ra.stop!=rb.stop:
            bad+=1; print('step',i,'entity',n,what,ra.stop,rb.stop,len(d),['%x'%x for x in d[:16]],last[-25:]); 
            if bad>3: break
            break
    if i%25==24: last.clear()
print(steps,'steps',bad,'bad',dict(C))
