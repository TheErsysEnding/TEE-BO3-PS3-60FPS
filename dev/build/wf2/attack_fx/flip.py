"""flip.py: runs the game's own function 2568 of the sprite job (which two pictures of a flipbook, which weight) with random elements in a small SPE interpreter.
Question: can an element that my rule calls 'one picture' (NOT (flag 10 and (fps or flag 4) and columns / rows)) ever show two different pictures?  fx's case: flag 20 (backwards) without flag 10"""
import sys,re,struct,random; sys.argv=['x']; sys.path.insert(0,'@BO3@/src/spu')
import emu; from emu import W,P,sp,M32,s32
F=lambda b:struct.unpack('>4f',b); f1=lambda x:struct.unpack('>f',struct.pack('>f',max(-3.4e38,min(3.4e38,x))))[0]; FP=lambda v:struct.pack('>4f',*[f1(x) for x in v]); H=lambda b:struct.unpack('>8H',b)
class S(emu.Spu):
    def __init__(s,path):
        s.I={}
        for l in open(path+'.txt',encoding='utf8',errors='replace'):
            m=re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*(?:#.*)?$',l)
            if m: s.I[int(m[1],16)]=(m[2],m[3].replace('\t',''))
        d=open(path+'.bin','rb').read(); s.ls=bytearray(0x40000); s.ls[0x4000:0x4000+len(d)]=d; s.r=[bytes(16)]*128; s.mem={}; s.ch={}; s.log=[]; s.hook={}; s.n=0
    def run1(s,pc,stop):
        n=0; R=s.r
        while pc!=stop:
            n+=1; assert n<3000; op,ar=s.I[pc]; A=ar.split(',') if ar else []; g=lambda k:int(A[k][1:]); im=lambda k:int(A[k],0); nx=pc+4; rel=lambda k:int(A[k],16)
            if op=='cgtbi': i=im(2); R[g(0)]=bytes(255*((b-256 if b>127 else b)>i) for b in R[g(1)])
            elif op=='ceqbi': i=im(2)&255; R[g(0)]=bytes(255*(b==i) for b in R[g(1)])
            elif op=='xsbh': R[g(0)]=struct.pack('>8H',*[(v&255 ^ 128)-128 & 0xffff for v in H(R[g(1)])])
            elif op=='ceqhi': i=im(2)&0xffff; R[g(0)]=struct.pack('>8H',*[0xffff*(v==i) for v in H(R[g(1)])])
            elif op in('brhz','brhnz'): v=W(R[g(0)])[0]&0xffff; nx=rel(1) if (v==0)==(op=='brhz') else nx
            elif op=='shl': R[g(0)]=P([x<<(y&63) if y&63<32 else 0 for x,y in zip(W(R[g(1)]),W(R[g(2)]))])
            elif op=='csflt': R[g(0)]=FP([s32(x)/2.0**im(2) for x in W(R[g(1)])])
            elif op=='cuflt': R[g(0)]=FP([x/2.0**im(2) for x in W(R[g(1)])])
            elif op=='cflts': R[g(0)]=P([max(-2**31,min(2**31-1,int(x*2.0**im(2)))) for x in F(R[g(1)])])
            elif op=='fm': R[g(0)]=FP([x*y for x,y in zip(F(R[g(1)]),F(R[g(2)]))])
            elif op in('fma','fms','fnms'): R[g(0)]=FP([x*y+z if op=='fma' else x*y-z if op=='fms' else z-x*y for x,y,z in zip(F(R[g(1)]),F(R[g(2)]),F(R[g(3)]))])
            elif op=='frest': R[g(0)]=FP([1/x if x else 3e38 for x in F(R[g(1)])])
            elif op=='fi': R[g(0)]=R[g(2)]                        # frest already gives the exact value here
            elif op=='rotmai': i=-im(2)&63; R[g(0)]=P([s32(x)>>min(i,31) for x in W(R[g(1)])])
            elif op=='mpyu': R[g(0)]=P([(x&0xffff)*(y&0xffff) for x,y in zip(W(R[g(1)]),W(R[g(2)]))])
            elif op=='mpyh': R[g(0)]=P([((x>>16)*(y&0xffff))<<16 for x,y in zip(W(R[g(1)]),W(R[g(2)]))])
            elif op=='fcgt': R[g(0)]=P([-(x>y) for x,y in zip(F(R[g(1)]),F(R[g(2)]))])
            elif op=='fcmgt': R[g(0)]=P([-(abs(x)>abs(y)) for x,y in zip(F(R[g(1)]),F(R[g(2)]))])
            elif op=='fs': R[g(0)]=FP([x-y for x,y in zip(F(R[g(1)]),F(R[g(2)]))])
            else:
                s.hook={}; s.n=0
                if pc==0xea0: R[3]=sp(rnd.randrange(max(1,W(R[5])[0]))); nx=W(R[0])[0]-0x4000; pc=nx; continue
                pc=emu.Spu.run(s,pc,[pc+4]+([rel(-1)] if op in('br','brsl','brz','brnz') and A[-1].startswith('0x') else [])+([(W(R[g(0)])[0]&0x3fffc)-0x4000] if op=='bi' else [])); continue
            pc=nx
        return n
rnd=random.Random(5); s=S('@BO3@/build/wf2/fx/spj/sprite_geo'); E,O=0x20003,0x21000; cnt={}; bad=[]; N=40000
for t in range(N):
    fl=rnd.randrange(128)|(128 if t%20 else 0); fps=rnd.choice((0,0,1,10,24,30,60,255)); lp=rnd.choice((0,0,1,2,255)); c0,c1=rnd.choice(((0,0),(1,1),(2,2),(3,3),(4,3),(1,0),(2,3))); n=1<<(c0+c1); first=rnd.randrange(n) if rnd.random()<.6 else 0; cnt2=rnd.choice((1,2,n,max(1,n-1),n//2 or 1))
    b=bytearray(16); b[0]=fl; b[1]=first; b[2]=fps; b[3]=lp; b[4]=c0; b[5]=c1; b[6:8]=struct.pack('>H',cnt2); s.ls[E:E+16]=b; s.ls[O:O+16]=bytes([0xaa]*16)
    age=rnd.choice((0.,1.,16.,33.,rnd.uniform(0,400),rnd.uniform(0,9000))); life=rnd.choice((0.,1.,.5,rnd.random(),rnd.random()))
    for i in range(80,128): s.r[i]=bytes(16)
    s.r[1]=sp(0x3f000); s.r[0]=sp(0x3ff00); s.r[3]=sp(E); s.r[4]=sp(rnd.getrandbits(32)); s.r[5]=sp(rnd.randrange(4096)); s.r[6]=FP([age]*4); s.r[7]=FP([life]*4); s.r[8]=sp(O); s.r[9]=sp(rnd.randrange(65536)); s.run1(0x2568,0x3bf00)
    a,c,w,cr=s.ls[O:O+4]; two=bool(fl&16 and (fps or fl&4) and (c0 or c1)); k=('flag 80 clear: no flipbook' if not fl&128 else 'my rule: two' if two else 'one, flag 20 without 10' if fl&48==32 else 'one, others'); q=cnt.setdefault(k,[0,0,0,0,0]); q[0]+=1; q[1]+=a!=c; q[2]+=w>0; q[3]+=w==255; q[4]+=a!=c and w==0
    if not two and a!=c: bad.append((fl,fps,lp,c0,c1,first,cnt2,age,life,(a,c,w,cr)))
print(N,'random elements'); print('%-28s %8s %18s %10s %12s %s'%('','elements','different pictures','weight > 0','weight = 255','different with weight 0'))
for k,q in sorted(cnt.items()): print('%-28s %8d %18d %10d %12d %8d'%(k,*q))
print('elements called one picture that show two different ones:',len(bad),bad[:3])
