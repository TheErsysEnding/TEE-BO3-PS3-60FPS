"""t_live.py [fire|r20]: like t_hooks.py, but with the code and words of the LIVE part: the loop that draws the effect surfaces (3ddd78) in the PPE interpreter, original against changed (hooks.S), over the surfaces that the simulated SPE job fx_draw wrote for this snapshot.
The game's own code sets the material constants (420788) and writes the records for the shortener (42a208); only the parts that touch other things (vertex constants, states, the draw command) are left out.
Checks: same triangles in the same order; every number of the pixel constants the same except z, w of constant 0; these are exactly what the marks of the surfaces and of the material say; registers that a function must keep are kept."""
import sys, struct, subprocess, json, collections; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/fpload','@BO3@/build/wf2/attack_sprite/pd']
sn=A[0] if A else 'fire'; import os; os.environ['BUILD']=os.environ.get('BUILD','bo3zmt26s'); import partlive as pl; pl.O='@BO3@/build/wf2/attack_sprite/x/obj/'; LB,LV,_=pl.make(json.load(open('@BO3@/build/wf2/fx/pd/part/part_fxd_live.json'))); LV=LV['1']; print('live part:',[('%x'%x,len(b)) for x,b in LB],['%x:%08x'%w for w in LV[:2]]); import ppcrun; H='@BO3@/build/wf2/attack_sprite/pd/'; AT,WK,SW=0xd3c000,0x2c9e000,0x2c9e200; ONE=0x3f800000
E=open('@BO3@/input/EBOOT.elf','rb').read(); code=open(H+'part/fxp.bin','rb').read(); sym={}
r=subprocess.run(['wsl','-e','nm','@BO3_WSL@/build/wf2/attack_sprite/pd/part/fxp.elf'],stdin=subprocess.DEVNULL,capture_output=True,text=True).stdout
for l in r.split('\n'):
    q=l.split()
    if len(q)==3: sym[q[2]]=int(q[0],16)
PL=json.load(open(H+'part/part_fxp.json'))['parts']['fxp']['places']
def branch(a,t): op,s=t.split(); return 0x48000000|(sym[s]-a)&0x3fffffc|(op=='bl')
def machine(new):
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); m.write(AT,code); m.write(WK,bytes(48))
    r=m.call(sym['.fxp_end']); w=m.r32(WK,12); print('marks of the materials by fxp:',w) if new else 0          # as after loading: programs exchanged, marks set (both runs, so the materials are the same)
    if new:
        for x,b in LB: m.write(x,b)
        n=0
        for a,w in LV:
            if a<0x500000: m.w32(a,w); n+=1
        assert n==2
    return m
def surfaces(m,v):
    b=subprocess.run(['wsl','-e','cat','/tmp/fxjob/%s_%s.out'%(v,sn)],stdin=subprocess.DEVNULL,capture_output=True).stdout; o=0; FE=m.r32(0xe0be58); T={}; K=[]
    while o<len(b):
        a,n=struct.unpack_from('>2I',b,o); d=b[o+8:o+8+n]; o+=8+n
        if FE+0x40000<=a<FE+0x44000 and n==16: T[(a-FE-0x40000)//16]=d; m.write(a,d)
        if n==8: K.append(struct.unpack('>Q',d)[0])
    return FE,T,sorted(k for k in K if (k&0xffff) in T)
Z=0x40000000
def run(new,sw=0):
    m=machine(new); FE,T,K=surfaces(m,'new' if new else 'old'); m.w32(SW,sw); L=[]; m.map(Z,0x80000); CTX,LST,KEY,S,C,B,REC,CON=Z,Z+0x100,Z+0x1000,Z+0x4000,Z+0x8000,Z+0xa000,Z+0x10000,Z+0x40000
    m.write(KEY,b''.join(struct.pack('>Q',k) for k in K)); m.w32(LST,KEY,len(K),0); m.w32(S+6248,FE); m.w32(S+7204,0x196957f+1); m.w32(C+160,B); m.w32(B+4,Z+0x80000); m.w32(B+8,CON); m.w32(B+32,0,REC,Z+0x40000); m.w32(B+44,0xffff0000)
    for a,v in ((0x3ddce4,1),(0x984b20,0),(0x423d0c,0),(0x4279bc,0),(0x423c04,0),(0x4247c0,0),(0x420438,0),(0x420180,0)): m.hook(a,v,log=False)
    def draw(x): p=x.regs.r[5]&0xffffffff; q=x.r32(p,2); L.append((x.r32(B+36),q[0],(x.regs.r[24]&0xffffffff),mat)); return 0
    m.hook(0x424890,py=draw,log=False); i=0; mats=[]; u=m.r32; last=None
    while i<len(K):
        mat=u(0x1975580+4*(K[i]>>32&0xfff)); ts=u(mat+24); ps=None
        for t in range(37):
            te=u(ts+12+4*t)
            if te:
                pa=te+8; pp=u(pa+8)
                if m.read(u(pp),19)==b'effect_simple.hlsl#': ps=(t,te,pa,pp); break
        assert ps,'material %x has no effect program'%mat
        t,te,pa,pp=ps; inf=u(pp+4,3); m.w32(C+344,mat,t,te,pa)
        if u(C+1184,2)!=inf[:2]: m.w32(C+1184,*inf); m.write(C+1200,bytes((0,1,0,0))); m.write(C+1232,bytes(32))       # as 421110: another program: everything new
        m.w32(CTX,S,C); m.w32(CTX+16,i,LST); n0=len(L); r=m.call(0x3ddd78,CTX); assert not r.abi and r.stop=='ret',(r,r.abi); assert r.r3>0; mats.append((mat,i,r.r3)); i+=r.r3
    # the records
    b=m.read(REC,u(B+36)-REC); o=0; R=[]; cur={}; tpl=None
    while o<len(b):
        assert b[o]==0xca,(hex(o),b[o:o+16].hex()); full,cnt=b[o+7],b[o+6]; tp=struct.unpack_from('>I',b,o+8)[0]; mk=int.from_bytes(b[o+16:o+32],'big'); q=o+32
        if full: cur={}; tpl=tp
        assert tp==tpl
        for k in range(128):
            if mk>>(127-k)&1: cur[k]=b[q:q+16]; q+=16
        o=q; R.append((REC+o,full,cnt,dict(cur)))
    D=[]; k=0
    for end,tri,first,mat in L:
        while k<len(R) and R[k][0]<=end: c=R[k][3]; k+=1
        D.append((tri,first,mat,c))
    print('new' if new else 'old','groups',len(mats),'surfaces',len(K),'draws',len(D),'records',len(R),'of them complete',sum(x[1] for x in R),'instructions',m.r32(SW+4)); return m,FE,T,K,D,len(R)
mo,FE,To,Ko,Do,_=run(0); mn,FE,Tn,Kn,Dn,_=run(1)
def idx(T,K): return [(struct.unpack('>IIHH',T[k&0xffff][:12]),T[k&0xffff][15],k) for k in K]
# expectation: for every draw its surfaces
I=idx(Tn,Kn); j=0; bad=mixed=0; C=collections.Counter(); px=collections.Counter()
for tri,first,mat,c in Dn:
    n=0; ms=[]
    while n<tri: (t,a,ao,ac),M,k=I[j]; j+=1; n+=t; ms.append(M); assert a==first+6*(n-t),'the surface lies elsewhere'
    assert n==tri; sc=mn.r32(mat+32); nc=mn.r32(mat+20)>>4&63; q=next(sc+32*i for i in range(nc) if mn.r32(sc+32*i)==0x5daffd11); x,y,z,w=mn.r32(q+16,4)
    eff={(ONE if (M&0x16==0x10 and w==ONE) else z, w|0x80000000 if (M&0x20 and w==ONE) else w) for M in ms}; mixed+=len(eff)>1; (ez,ew),*_=eff          # what every surface of the draw needs: must be the same for all of them
    got=struct.unpack('>4I',c[0]); bad+=got!=(x,y,ez,ew); C['one picture' if got[2] else 'two pictures','no soft edge' if got[3]>>31 else 'soft edge']+=1; px['one' if got[2] else 'two','hard' if got[3]>>31 else 'soft']+=tri
print('surfaces used',j,'of',len(I),'| draws with wrong marks',bad,'mixed',mixed,'| draws',dict(C),'| triangles',dict(px))
# same picture: triangles in the same order with the same other constants
def flat(D): return [(first+6*i,mat,tuple(sorted((k,v if k else v[:8]) for k,v in c.items()))) for tri,first,mat,c in D for i in range(tri)]
print('triangles old',sum(d[0] for d in Do),'new',sum(d[0] for d in Dn),'| same order, material and other constants:',flat(Do)==flat(Dn))
for sw in (8,4,2,1):
    m,_,T,K,D,_=run(1,sw); st=0
    for tri,first,mat,c in D: sc=m.r32(mat+32); nc=m.r32(mat+20)>>4&63; q=next(sc+32*i for i in range(nc) if m.r32(sc+32*i)==0x5daffd11); st+=struct.unpack('>4I',c[0])!=m.r32(q+16,4)
    print('switch word',sw,'draws',len(D),'with other numbers than the material:',st,'| triangles the same:',flat(D)==flat(Do))
