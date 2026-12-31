"""pose with two threads: thread A stands inside pb_hit / pb_geo / pb_par at any instruction, meanwhile thread B (own stack) makes a complete call for another object with the same place in the table, or somebody changes the object of A.
a) the answer of A must be the one of the original (when its object was not changed); b) afterwards every object must get right answers out of the table; c) B is stopped in the middle, A runs completely, then B goes on"""
import sys,random,struct,json,os,time; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf1/r2_server']; import ppcrun
SEED=int(sys.argv[1]); N=int(sys.argv[2]); SRC=sys.argv[3]; R=random.Random(SEED); m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/fire'); m.thread('server'); m.quiet(); m.option('strict',1); import mk
NS_=int(SRC); WSZ=128+NS_*4*132; AT,WK=0xd3ed00,0x2c96600; b,sym=mk.build('pose2',AT,['-DSETS=%du'%NS_],WORK=WK,STAT=1); m.map(0xd30000,0x20000); m.write(AT,b)
O=[]
for e in range(1024):
    for a in (m.call(0x5b8b04,e).r3&0xffffffff,m.call(0x5b91c8,e,0).r3&0xffffffff):
        if a and m.read(a+154,1)[0]: O.append(a)
m.reset()
SH=0x40000000; m.map(SH,0x20000); O1,O2,SA,SB=SH+0x100,SH+0x200,SH+0x8000,SH+0x18000
# objects that fall into the same place of the table: made by different hide words with the same hash: hide[0] + d, hide[1] - d gives the same place, another key
def ref(kind,a,mask,bits):
    m.write(O2,bytes(32) if kind!='par' else bits+bytes(8)); 
    if kind=='hit': m.call(sym['.o_hit'],a,O2)
    elif kind=='geo': m.call(sym['.o_geo'],a,mask,O2)
    else: m.call(0x633204,a,O2)
    return m.read(O2,24)
def entry(kind): return {'hit':sym['.pb_hit'],'geo':sym['.pb_geo'],'par':sym['.pb_par']}[kind]
def args(kind,a,mask,out): return (a,out) if kind!='geo' else (a,mask,out)
bad=0; runs=0; T=time.time(); ZO=[a for a in O if m.r32(a+152)>>16>(96 if 'big' in sys.argv else 50)]
for c in range(N):
    a=R.choice(ZO if R.random()<.85 else O); h=[R.getrandbits(32) if R.random()<.3 else 0 for _ in range(3)]; d=R.choice((1<<R.randrange(1,31),R.getrandbits(31)))
    CP=SH+0x1000; CPm=CP; body=bytearray(m.read(a,160)); struct.pack_into('>3I',body,12,*h); m.write(CP,bytes(body)); body2=bytearray(body); h2=[(h[0]+d)&0xffffffff,(h[1]-d)&0xffffffff,h[2]]; struct.pack_into('>3I',body2,12,*h2)
    if 'big' in sys.argv: d4=1<<R.randrange(16,32); struct.pack_into('>I',body2,24,struct.unpack_from('>I',body2,24)[0]+d4&0xffffffff); struct.pack_into('>I',body2,12,h2[0]-d4&0xffffffff); h2=list(struct.unpack_from('>3I',body2,12))
    CQ=SH+0x1100; m.write(CQ,bytes(body2))       # twin objects: same models, other hidden bones, same place
    kA=R.choice(('hit','geo','par')); kB=R.choice(('hit','geo')); MA=R.choice((0x2806831,1,0x11)); MB=R.choice((0x2806831,1,0x11,MA)); bits=ref('hit',CP,0,b'') if R.random()<.7 else ref('geo',CP,MA,b'')
    m.write(WK,bytes(WSZ)); pre=R.randrange(4); fill=R.randrange(7)
    for i_ in range(fill):                             # more twins: the set of places is full, a new one throws one of them out
        bz=bytearray(body); dz=1<<(i_+3)|0x01000000; struct.pack_into('>3I',bz,12,(h[0]+dz)&0xffffffff,(h[1]-dz)&0xffffffff,h[2]); m.write(SH+0x1200,bytes(bz)); m.call(sym['.pb_hit'],SH+0x1200,O2)
    if pre&1: m.call(entry('hit'),CP if R.random()<.5 else CQ,O2); 
    if pre&2: m.call(entry('geo'),CP if R.random()<.7 else CQ,MA,O2)
    if pre==3: m.call(entry('hit'),CP,O2)
    m.keep(); wantA=ref(kA,CP,MA,bits); m.reset()
    m.write(O1,bytes(32) if kA!='par' else bits+bytes(8)); m.keep(); full=m.call(entry(kA),*args(kA,CP,MA,O1)); n=full.n; m.reset()
    mode=R.choice(('B full','object','B stopped'))
    pts=range(0,n+1) if n<160 else sorted(R.sample(range(n+1),120))
    if mode=='B stopped': nb=m.call(entry(kB),*args(kB,CQ,MB,O2),regs={'r1':SB}).n; m.reset(); pts=range(0,nb+1) if nb<160 else sorted(set(R.sample(range(nb+1),60))|set(range(max(0,nb-110),nb+1)))
    for k in pts:
        runs+=1
        if mode!='B stopped':
            Ra=m.start(entry(kA),args(kA,CP,MA,O1)); r=m.go(Ra,limit=k,check=False) if k else None
            if mode=='B full': m.call(entry(kB),*args(kB,CQ,MB,O2),regs={'r1':SB})
            else: m.poke(CP+12,struct.pack('>3I',*h2))
            if r is None: r=m.go(Ra,check=False)
            elif r.stop=='limit': r=m.go(r.regs,check=False)
            ok=r.stop=='ret'; got=m.read(O1,24)
            if mode=='B full' and got!=wantA: ok=False
        else:
            Rb=m.start(entry(kB),args(kB,CQ,MB,O2),regs={'r1':SB}); r=m.go(Rb,limit=k,check=False) if k else None
            q=m.call(entry(kA),*args(kA,CP,MA,O1)); got=m.read(O1,24); ok=got==wantA and q.stop=='ret'
            if r is None: r=m.go(Rb,check=False)
            elif r.stop=='limit': r=m.go(r.regs,check=False)
            ok=ok and r.stop=='ret'
        if m.r32(WK+4): ok=False                       # the lock must be free again
        # afterwards: all questions for both objects
        if ok:
            for x in (CP,CQ):
                for kk,mk in (('hit',0),('geo',MA),('geo',MB)):
                    m.write(O2+64,bytes(32)); m.call(entry(kk),*args(kk,x,mk,O2+64)); g=m.read(O2+64,24)
                    if g!=ref(kk,x,mk,b''): ok=False
        if not ok:
            bad+=1
            if bad<6: print('WRONG case',c,mode,kA,kB,'at instruction',k,'of',n,hex(a),wantA.hex(),got.hex(),r.stop,r.msg)
        m.reset()
print(N,'cases',runs,'interruptions',bad,'wrong, %.0f s'%(time.time()-T))
