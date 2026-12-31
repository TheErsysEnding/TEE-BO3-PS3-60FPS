"""t_map.py snap seed seconds [mut=N]: r2_rays' map.S (t_tree) against 59a8a8, through 59b560 (trace of a ray or body through the world).
Compared: the answer, all changed memory (clean stack), callee-saved registers, and the exact list of brushes that pass the box tests of 5999c8 (599b20) and of ground pieces / fixed objects that pass the box test of 595574 (595634), each with the fraction at that moment."""
import sys, os, struct, random, collections, json, math, time; AA=sys.argv[1:]; sys.argv=['x']; import tst; from tst import *
snap,seed,SEC=AA[0],int(AA[1]),float(AA[2]); MUT=next((int(a[4:]) for a in AA if a.startswith('mut=')),0); R=random.Random(seed); M32=0xffffffff
CFG=next((a[4:] for a in AA if a.startswith('cfg=')),'@BO3@/build/wf1/r2_rays/live/map.json'); J=json.load(open(CFG)); NST=next((int(a[4:]) for a in AA if a.startswith('nst=')),0); J['parts']['map']['defs']=dict(NST=NST) if NST else {}; json.dump(J,open('bld/map%d.json'%os.getpid(),'w')); B_,V_=build('@BO3@/build/wf1/attack_r2_main/bld/map%d.json'%os.getpid()); sym=base.SYM['map']
m=mach(snap,'main',B_,()); FN=0x59b560; CALLS=[]
def cap(m):
    r=[x&M32 for x in m.regs.r[3:11]]; g=lambda a,n: struct.unpack('>%df'%n,m.read(a,4*n)); CALLS.append((g(r[1],3),g(r[2],3),g(r[3],3),g(r[4],3),r[5],m.read(r[6],40))); return 'original'
QQ=[]
def cq(m): QQ.append(m.r32((m.regs.r[3]&M32)+228)); return 'original'
m.hook(FN,py=cap,log=False); m.hook(0x59a8a8,py=cq,log=False); r=go(m,'main',snap); m.unhook(FN); m.unhook(0x59a8a8); m.reset(); m.option('cleanstack',1)
P=[(a,w) for a,w in V_['1']]; OLD=[(a,m.r32(a)) for a,w in P]
if 'tall' in os.environ.get('ELF',''):
    import elfs_w as W_; m.close(); m=mach(snap,'main',(),()); P=[(0x59a8a8,m.r32(0x59a8a8))]; OLD=[(0x59a8a8,W_.O.w(0x59a8a8))]; m.option('cleanstack',1); print('part in the build at %x'%W_.tgt(*P[0]))
if 1: pass
print(snap,len(CALLS),'real calls',[('%x'%a,'%x'%w) for a,w in P])
cm=m.r32(0xe138d0); print('tables',collections.Counter('%x'%q for q in QQ),'%x'%cm); bs=QQ[0]; nb=struct.unpack('>H',m.read(bs+56,2))[0]; br=m.r32(bs+60); BR=[struct.unpack('>3f',m.read(br+96*i,12))+struct.unpack('>3f',m.read(br+96*i+16,12)) for i in range(nb)]; print('map %x brushes %d nodes %d'%(cm,nb,m.r32(cm+92)))
B=0x2c9c000; RES,SA,EA,MI,MA,CX=(B+128*i for i in range(6)); m.write(B,bytes(1024)); m.keep()
sizes=sorted({(c[2],c[3]) for c in CALLS}); masks=sorted({c[4] for c in CALLS})+[M32,1,0x2000,0x80]; ctxs=sorted({c[5] for c in CALLS if struct.unpack_from('>I',c[5],8)[0]==0}); P0=[c[0] for c in CALLS]+[c[1] for c in CALLS]
PN=float(next((a[4:] for a in AA if a.startswith('nan=')),'.04')); SP=[float('nan'),float('inf'),float('-inf'),-0.0,1e-40,-1e-42,1e30,-1e30,3e38,1.17549435e-38,0.0]
f32=lambda x: struct.unpack('>f',struct.pack('>f',x))[0]
def pt(sz):
    k=R.random()
    if k<.35: return [x+R.uniform(-60,60) for x in R.choice(P0)]
    b=R.choice(BR); p=[]
    for i in range(3):
        lo,hi=b[i],b[i+3]; q=R.random()
        x=lo if q<.15 else hi if q<.3 else R.uniform(lo,hi) if q<.6 else lo-sz[1][i] if q<.7 else hi-sz[0][i] if q<.8 else lo-sz[1][i]-.125 if q<.85 else hi-sz[0][i]+.125 if q<.9 else hi+R.uniform(-9,9)
        p.append(x)
    return p
def ray():
    z=R.choice(sizes) if R.random()<.5 else ((0.,)*3,)*2 if R.random()<.6 else (tuple(-R.uniform(0,40) for _ in range(3)),tuple(R.uniform(0,70) for _ in range(3)))
    s=pt(z); k=R.random()
    if k<.35: e=pt(z)
    elif k<.5: e=list(s); q=R.randrange(3); e[q]+=R.choice((-1,1))*R.choice((8192,1000,64,1,.125,1e-3))
    elif k<.55: e=list(s)
    else:
        a,b=R.uniform(0,2*math.pi),R.gauss(0,.5); d=[math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]; l=R.choice((8192,R.uniform(100,4000),R.uniform(0,200),10**R.uniform(-5,1))); e=[s[i]+d[i]*l for i in range(3)]
    if R.random()<PN:
        for _ in range(R.randint(1,3)): R.choice((s,e))[R.randrange(3)]=R.choice(SP)
    return s,e,z,R.choice(masks) if R.random()<.9 else R.getrandbits(32),R.choice(ctxs)
seq=[]
def h(m): g=m.regs.r; seq.append((g[4]&M32,m.r32((g[5]&M32)+16))); return 'original'
def h2(m): g=m.regs.r; seq.append((g[4]&M32,m.r32((g[25]&M32)+16),1)); return 'original'
m.hook(0x599b20,py=h,log=False); m.hook(0x595634,py=h2,log=False)
def clip(x):
    try: return struct.pack('>f',x)
    except OverflowError: return struct.pack('>f',math.copysign(3e38,x))
def one(v,on,lim=5*10**6):
    seq.clear(); m.reset()
    for a,w in (P if on else OLD): m.poke(a,struct.pack('>I',w))
    s,e,z,mk,cx=v
    for a,p in ((SA,s),(EA,e),(MI,z[0]),(MA,z[1])): m.poke(a,b''.join(clip(x) for x in p))
    m.poke(CX,cx+bytes(24)); m.poke(RES,bytes(range(64))); x=m.call(FN,RES,SA,EA,MI,MA,mk,CX,limit=lim,check=False)
    ig={a+i for a,_ in P for i in range(4)}; M={a+i:c for a,o,b in m.changed() for i,c in enumerate(b) if a+i not in ig}
    return x.stop if x.stop=='ret' else 'other',m.read(RES,64),M,list(seq),tuple(x.abi or ()),x
def same(a,b): return a[0]==b[0]=='ret' and a[1:5]==b[1:5] or a[0]==b[0]=='other'
t0=time.time(); n=bad=hit=ns=no=nn=0; C=collections.Counter(); KEEP=[]
while time.time()-t0<(SEC if not MUT else 25):
    v=ray(); a=one(v,0); sa=a; b=one(v,1); n+=1; f=struct.unpack('>f',a[1][16:20])[0]; C['hit' if 0<f<1 else 'start' if f==0 else 'free' if f==1 else 'odd']+=1; ns+=len(a[3]); no+=a[5].n; nn+=b[5].n; C['end '+a[0]]+=1
    if MUT and len(a[3])>0: KEEP.append((v,a))
    fin=all(abs(x)<2**31 for x in v[0]+v[1]); C['not finite or above 2^31']+=not fin; C['of these instructions old']+=0 if fin else a[5].n; C['.. new']+=0 if fin else b[5].n
    if not same(a,b):
        bad+=1; C['DIFFERENT and finite']+=fin; C['different ANSWER, not finite']+=a[1]!=b[1] and not fin
        if fin and C['DIFFERENT and finite']<6 or bad<2: print('DIFFERENT',n,v,a[0],b[0],m.where(b[5])[:200],'answer same' if a[1]==b[1] else (a[1].hex(' ',4),b[1].hex(' ',4)),'seq',len(a[3]),len(b[3]),[x for x in zip(a[3],b[3]) if x[0]!=x[1]][:2],a[4],b[4],['%x'%x for x in set(a[2])|set(b[2]) if a[2].get(x)!=b[2].get(x)][:8])
print('%s: %d rays, %d different, passed box tests %d, instructions %.0f -> %.0f, %s'%(snap,n,bad,ns,no/n,nn/n,dict(C)),flush=True)
if MUT:
    code=B_ if isinstance(B_,(bytes,bytearray)) else None; at=0xd44000; W=[m.r32(at+4*i) for i in range(756)]; found=0; left=[]; t1=time.time(); done=0; idx=R.sample(range(5,740),735)
    KEEP.sort(key=lambda x:-len(x[1][3])); T=KEEP[:12]+R.sample(KEEP[12:],min(60,len(KEEP)-12))
    for i in idx:
        if done>=MUT or time.time()-t1>SEC: break
        w=W[i]; op=w>>26
        if w in (0x60000000,) or op==31 and (w>>1&1023) in (278,): continue
        w2=w^(1<<R.choice(range(0,16) if op in (14,15,32,34,36,40,48,50,52,24,10,11,7) else range(11,26) if op!=4 else range(6,26))) if op not in (16,18) else w^(0x01000000 if op==16 else 4)
        m.reset(); m.write(at+4*i,struct.pack('>I',w2)); m.keep(); done+=1; ok=False
        for v,a in T:
            try: b=one(v,1,300000)
            except Exception as e: ok=True; break
            if not same(a,b): ok=True; break
        found+=ok; 
        if not ok: left.append((at+4*i,w,w2))
        m.reset(); m.write(at+4*i,struct.pack('>I',w)); m.keep()
    print('mistakes put in',done,'found',found); print(' '.join('%x:%08x>%08x'%x for x in left[:60]))
m.close()
