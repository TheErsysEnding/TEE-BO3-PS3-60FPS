"""own test of pose: long sequences of changes and questions. Every step changes something in the memory (as the game can do it) and asks pb_hit / pb_geo / pb_par of the new code and the original (.o_hit, .o_geo, 633204) for the same object: results must be equal, everything else in memory untouched.
Changes: hidden bones (limbs lost), models switched off, a model added / taken away / exchanged (gibs), the list of bones they hang on, an object that takes over the address of another one with other models, own models with other contents at the same address (new map: only with 'map')"""
import sys,random,struct,json,os,time; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf1/r2_server']; import ppcrun
SEED=int(sys.argv[1]); N=int(sys.argv[2]); SNAP=sys.argv[3]; SRC=sys.argv[4]; R=random.Random(SEED); m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+SNAP); m.thread('server'); m.quiet(); m.option('strict',1); m.option('cleanstack',1); import mk
NS_=int(SRC); WSZ=128+NS_*4*132; AT,WK=0xd3ed00,0x2c96600; b,sym=mk.build('pose2',AT,['-DSETS=%du'%NS_],WORK=WK,STAT=1); m.map(0xd30000,0x20000); m.write(AT,b)
if 'ik' in sys.argv: bi,si=mk.build('ik',0xd44000); m.write(0xd44000,bi); m.w32(0x68c7cc,mk.word(0x68c7cc,'b ik_ask',si))
m.keep()
O=[]
for e in range(1024):
    for k,a in (('s',m.call(0x5b8b04,e).r3&0xffffffff),('c',m.call(0x5b91c8,e,0).r3&0xffffffff)):
        if a: O.append((k,e,a))
m.reset(); m.keep()
OB={a:bytearray(m.read(a,160)) for k,e,a in O}
def desc(a):
    n=m.read(a+154,1)[0]; p=m.r32(a+8); return n,p,(m.read(p,6*n) if n else b'')
D={a:desc(a) for a in OB}; ZO=[a for a in OB if struct.unpack('>H',OB[a][152:154])[0]>(96 if 'big' in sys.argv else 50)]; AL=[a for a in OB if D[a][0]]; print(len(AL),'objects',len(ZO),'figures')
LISTS=0x40000000; m.map(LISTS,0x120000); OUT=LISTS+0x11f000; m.keep()
bad=0; cnt={}
def q(kind,a,mask,bits):
    global bad
    r=[]
    for f in (0,1):
        m.write(OUT,bytes([0xcd]*32) if kind!='par' else bits+bytes(8))
        if kind=='hit': x=m.call(sym['.o_hit'] if not f else sym['.pb_hit'],a,OUT)
        elif kind=='geo': x=m.call(sym['.o_geo'] if not f else sym['.pb_geo'],a,mask,OUT)
        else: x=m.call(0x633204 if not f else sym['.pb_par'],a,OUT)
        r.append(m.read(OUT,32))
        if x.abi: bad+=1; print('kept registers',x.abi,kind,'new' if f else 'old',hex(a))
    if r[0]!=r[1]:
        bad+=1
        if bad<6: print('DIFFERENT',kind,hex(a),hex(mask),r[0].hex(),r[1].hex(),'models',D[a][0])
    cnt[kind]=cnt.get(kind,0)+1; return r[0]
def rb(a):
    t=m.r32(a+152)>>16; v=(R.getrandbits(192)&R.getrandbits(192))>>192-t<<192-t if t else 0; return struct.pack('>6I',*[v>>160-32*i&0xffffffff for i in range(6)])
cur={}; nl=0; T=time.time(); MASKS=(0x2806831,0x1,0x10,0x11,0x281,0xffffffff,0x02000000,0x800,0x2000,0)
for s in range(N):
    a=R.choice(ZO if R.random()<.8 else AL); w=R.random()
    if w<.10: m.w32(a+12,*[R.getrandbits(32) if R.random()<.4 else 0 for _ in range(6)])
    elif w<.12: i=R.randrange(max(1,m.r32(a+152)>>16)); m.w32(a+12,*[0x80000000>>(i&31) if j==i>>5 else 0 for j in range(6)])       # one bone hidden
    elif w<.18: m.write(a+12,bytes([0])*24)
    elif w<.24: m.w32(a+132,R.randrange(64) if R.random()<.7 else 0)
    elif w<.45:                                        # the object gets the models of another one (memory of a freed figure given to a new one), possibly with one model more, less or exchanged
        c=R.choice(ZO if R.random()<.8 else AL); n,p,x=D[c]; ms=list(struct.unpack('>%dI'%n,x[:4*n])); at=list(struct.unpack('>%dH'%n,x[4*n:6*n])); y=R.random()
        if y<.3 and n>1: ms.pop(); at.pop()
        elif y<.5 and n<8: d=R.choice(ZO); j=R.randrange(D[d][0]); ms.append(struct.unpack('>I',D[d][2][4*j:4*j+4])[0]); at.append(R.choice(at))
        elif y<.6 and n>1: j=R.randrange(1,n); at[j]=R.choice((at[j],0,5,0xffff))
        tot=sum(m.read(z+188,1)[0] for z in ms)
        if tot<=192:
            q0=LISTS+0x80*(nl%0x2000); nl+=1; m.write(q0,struct.pack('>%dI%dH'%(len(ms),len(at)),*ms,*at)); x=bytearray(OB[c]); m.write(a,bytes(x[:8])); m.w32(a+8,q0); m.write(a+12,bytes(24)); m.write(a+128,bytes(x[128:136])); m.write(a+152,struct.pack('>HB',tot,len(ms))); D[a]=(len(ms),q0,b'')
            D[a]=(len(ms),q0,m.read(q0,6*len(ms)))
    elif w<.47: m.w32(WK+4,R.choice((0,0,1)))          # somebody else holds the lock (or it is free)
    for _ in range(R.choice((1,2,3))):
        z=R.random()
        if z<.45: h=q('hit',a,0,0)
        elif z<.85: h=q('geo',a,R.choice(MASKS),0)
        if z>.7:
            g=q('geo',a,R.choice(MASKS),0); h=q('hit',a,0,0); u=bytes(x|y for x,y in zip(g[:24],h[:24])); q('par',a,0,u if R.random()<.6 else g[:24] if R.random()<.5 else rb(a))
    if s%997==0: m.w32(WK+4,0)
ch=[(x,len(n)) for x,o,n in m.changed() if not(WK<=x<WK+WSZ or LISTS<=x<LISTS+0x120000) and not any(a+12<=x<a+160 or a<=x<a+12 for a in OB)]
print(N,'steps',cnt,bad,'different; counters hits misses merged busy parents turn out',m.r32(WK+8,7),'other memory changed',[(hex(x),n) for x,n in ch][:6],'%.0f s'%(time.time()-T))
