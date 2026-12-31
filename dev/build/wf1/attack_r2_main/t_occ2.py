"""t_occ2.py seed cases snap [mut=N]: 3ee3a8 of the game against the part occ (r2_server/final/occ.S), both through a switch word, bulk compare: changed memory, end, registers that must be kept.
Own numbers: every float of shapes, matrix, eye, axis, near distance may be NaN, infinity, -0, denormal, huge, tiny; n = 0 .. 200 shapes; many shapes in front of the camera so that the list of 64 is full.
mut=N: N versions of the new code with one instruction changed on purpose; how many are found?"""
import os, sys, struct, random, math, collections, time; AA=[x for x in sys.argv[1:] if '=' not in x]; O_=dict(x.split('=',1) for x in sys.argv[1:] if '=' in x); sys.argv=['x']
import tst; from tst import *
seed,trials,snap=int(AA[0]),int(AA[1]),AA[2]; R=random.Random(seed)
TALL='tall' in os.environ.get('ELF','')
if TALL: import elfs_w as W_; OCL=W_.tgt(0x3ee718,W_.E(os.environ['ELF']).w(0x3ee718)); B=(); print('part in the build at %x'%OCL)
else: B,VV=build('@BO3@/build/wf1/r2_server/live_occ.json'); OCL=0xd40600
m=mach(snap,'main',B,())
src=open('@BO3@/build/wf1/r2_server/t_occ.py',encoding='utf8').read()
g=src[src.index('A={}\n'):src.index("FREE=0x0a000000")]; exec(g)
h2=src[src.index('def mul('):src.index('C=collections.Counter()')]; exec(h2)
FREE=0x40000000; m.map(FREE,0x20000); FL=FREE+0x1f000; AS=0xda0000
def br(a,t): return 0x48000000|(t-a)&0x3fffffc
m.w32(AS,0x3d800000|FL>>16,0x618c0000|FL&0xffff,0x39600000,0x916c0000,br(AS+16,0x3ee3a8)); m.w32(AS+0x40,0x3d800000|FL>>16,0x618c0000|FL&0xffff,0x39600001,0x916c0000,br(AS+0x50,0x3ee3a8))
m.w32(AS+0x80,0x3c600000|FL>>16,0x60630000|FL&0xffff,0x80630000,0x2c030000,0x41820008,br(AS+0x94,OCL),0x3c6000e1,br(AS+0x9c,0x3ee71c)); m.w32(0x3ee718,br(0x3ee718,AS+0x80)); m.keep()
SP=[b'\x7f\x80\0\0',b'\xff\x80\0\0',b'\x7f\xc0\0\0',b'\xff\xc1\x23\x45',b'\x7f\x81\0\1',b'\0\0\0\1',b'\x80\0\0\0',b'\0\0\0\0',b'\x80\x7f\xff\xff',b'\x7f\x7f\xff\xff',b'\xff\x7f\xff\xff',b'\0\x80\0\0',b'\x4b\0\0\0',b'\x33\0\0\0',b'\x3f\x80\0\0']
def dense(E,F):
    """many shapes that look at the camera: list full, replacement"""
    n=R.choice([60,63,64,65,66,70,90,130,200]); O=[]; up=[0,0,1]; rt=[F[1],-F[0],0]; l=math.hypot(*rt[:2]) or 1; rt=[x/l for x in rt]; same=R.random()<.3; q=[]
    for i in range(n):
        o=list(OCC[R.randrange(N)]); z=R.uniform(60,3000) if not q or not same or R.random()<.6 else R.choice(q); q.append(z); s=z*R.uniform(.02,.5); c=[E[j]+z*F[j]+rt[j]*R.uniform(-.4,.4)*z*(0 if same else 1) for j in range(3)]
        P=[[c[j]+s*(a*rt[j]+b*up[j]) for j in range(3)] for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if R.random()<.5: P=P[::-1]
        o[5:]=[x for p in P for x in p]; o[0]=1; O.append(struct.pack('>5I12f',*o))
    return n,b''.join(O)
stat=collections.Counter()
def cases(k,special=.4,seedx=None):
    for t in range(k):
        v,E=camera(); F=struct.unpack('>3f',v[272:284])
        try: n,O=(dense if R.random()<.5 else shapes)(E,F)
        except Exception: continue
        if R.random()<.02: n=0
        nd=struct.pack('>f',R.choice([0,0,-1.0,10.0,300.0,1e30])); mem={}
        if R.random()<special:
            stat['special']+=1; x=bytearray(O); vv=bytearray(v)
            for _ in range(R.choice([1,1,2,5,40])):
                w=R.random()
                if w<.7: p=68*R.randrange(max(n,1))+20+4*R.randrange(12); x[p:p+4]=R.choice(SP)
                elif w<.8: p=128+4*R.randrange(16); vv[p:p+4]=R.choice(SP)
                elif w<.9: p=R.choice([256,260,264,272,276,280]); vv[p:p+4]=R.choice(SP)
                else: nd=R.choice(SP)
            O=bytes(x); v=bytes(vv)
        yield {'args':(FREE,r4),'mem':{FREE:v,FREE+0x1000:O,W+996:struct.pack('>2I',n,FREE+0x1000),0x19679b8:R.choice([nd,struct.pack('>f',V[0]*0+0.0)]) if R.random()<.6 else m0,0x1973280:struct.pack('>I',R.choice([0,5,64]))}}
m0=m.read(0x19679b8,4); IG=((FL,FL+4),)
if 'mut' not in O_:
    t=time.time(); n,bad=m.check(AS,AS+0x40,cases(trials),ignore=IG,ret=()); print(snap,'cases',n,'different',bad,dict(stat),'instructions per call old %d new %d, %.0f s'%(m.stat[0]/n,m.stat[1]/n,time.time()-t))
    # how full was the list?
    C=collections.Counter()
    for c in cases(min(200,trials)):
        [m.write(a,b) for a,b in c['mem'].items()]; r=m.call(AS+0x40,FREE,r4,check=False); C[min(64,m.r32(0x1973280))//8*8 if m.r32(0x1973280)<64 else 64]+=1; m.reset()
    print('kept shapes in 200 of them:',dict(sorted(C.items())))
else:
    code=m.r32(0xd40600,2596//4); found=0; T=0; left=[]; pick=R.sample(range(len(code)),int(O_['mut'])); LC=list(cases(60,.3)); t=time.time()
    import io,contextlib
    for i in pick:
        w=code[i]; op=w>>26
        if w in (0x60000000,): continue
        if op in (59,63): nw=w^(1<<11) if R.random()<.5 else w^(1<<16)     # other source register
        elif op in (48,50,52,54,32,36): nw=w^4                             # neighbour word
        elif op==16: nw=w^(1<<24)                                          # opposite condition
        elif op in (10,11): nw=w^1
        elif op in (14,15): nw=w^1 if op==15 else w^4
        elif op==31: nw=w^(1<<11)
        elif op==21: nw=w^(1<<1)
        elif op==18: continue
        else: nw=w^(1<<16)
        m.w32(0xd40600+4*i,nw); m.keep(); T+=1; b=0
        with contextlib.redirect_stdout(io.StringIO()):
            for j in range(0,60,20):
                try: n,b=m.check(AS,AS+0x40,LC[j:j+20],ignore=IG,ret=(),limit=3*10**6,show=0)
                except Exception as e: b=1
                if b: break
        if b: found+=1
        else: left.append((hex(0xd40600+4*i),'%08x'%w,'%08x'%nw))
        m.w32(0xd40600+4*i,w); m.keep()
    print('changed on purpose',T,'found',found,'%.0f s'%(time.time()-t),'not found:',left[:60])
m.close()
