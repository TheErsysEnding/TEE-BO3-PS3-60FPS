"""pmtest.py variant[,variant] runs [seed]: random mixes of SPEs (real kernel code) and PPE threads (model); see pmsim.py"""
import pmsim as p, random, struct, sys, time, collections, os
CL=int(os.environ.get('CL','0'))      # 1: the adder raises the number of the queue last
from mkpm import *
import steps, mkimg
LAB=0x52000020; EXT=0x53000000
SYM={}; FREE=0xe464a0; GL=0xe464d8; QS=(0xe46850,0xe46810,0xe46750,0xe46790,0xe46890,0x212b6a0); TY=0x50000000; DE=0x50002000; GR=0x50004000; ND=0x51000000; REC=0x38f79ec0
def image(names):
    """-> (image, extension) with the named small steps in it"""
    if names[0] in ('take_ip','kn_ip'): im,x,W,s=mkimg.inplace(names[0]=='kn_ip',EXT); SYM.clear(); SYM.update(s); return im,(x,0x2a00,EXT)
    if 'take' in names or 'kn' in names: im,s=mkimg.image2('kn' in names); SYM.clear(); SYM.update(s); return im,(b'',0)
    if 'nt' in names or 'early' in names: im,s=mkimg.image([n for n in names if n in('pmread','k1','k2')],early='early' in names); SYM.clear(); SYM.update(s); return im,(b'',0)
    code,Pt,s,b=steps.make(); im=bytearray(p.IMG); ext=(b'',0)
    if any(n.startswith('k') for n in names): [struct.pack_into('>I',im,a-0xb0a100,w) for a,o,w in code]
    for n in names:
        if n in ('old',''): continue
        for a,o,w in Pt[n]: assert struct.unpack_from('>I',im,a-0xb0a100)[0]==o; struct.pack_into('>I',im,a-0xb0a100,w)
    return bytes(im),ext
class Sys:
    def __init__(s,seed,img,ext,nspe=3,njobs=20,adders=2,takers=1,extra=6,leave=.02,snap='fire',queues=QS,nval=0,pcond=.4):
        r=s.r=random.Random(seed); m=s.m=p.Mem(snap); m.add(TY,0x1000); m.add(DE,0x1000); m.add(GR,0x1000); m.add(LAB&~4095,0x1000); m.wr(LAB,bytes(4)); (m.add(EXT,0x1000),m.wr(EXT,ext[0])) if len(ext)==3 else 0; s.nval=nval; s.ntak=takers; s.pcond=pcond; s.val={}; s.q=queues; s.img=img
        n=len(QS)+njobs+extra; m.add(ND,144*(n+2)+4096); s.nodes=[ND+144*i for i in range(n)]; m.wr(ND,r.randbytes(144*n)); r.shuffle(s.nodes); L=list(s.nodes)
        for q in QS: x=L.pop(); m.wr(q,struct.pack('>16I',q,0,FREE,0,0,0,x,r.randrange(1<<32),x,r.randrange(1<<32),q+8,0,0,0xfc,0,0)); m.wr(x,struct.pack('>2I',0,r.randrange(1<<32)))
        for a,b in zip(L,L[1:]+[0]): m.wr(a,struct.pack('>2I',b,r.randrange(1<<32)))
        m.wr(FREE,struct.pack('>2I',L[0],r.randrange(1<<32))); m.wr(GL,bytes(8)); s.nt=r.choice([1,2,3,6])
        for i in range(6): m.wr(TY+40*i,struct.pack('>10I',0xa00000,2,0x1000+i,0x5a000000+0x10000*i,0x1000+0x80*i,0,0,0,0,0)); m.wr(DE+48*i,struct.pack('>12I',TY+40*i,72,0,0,0,0,0,0,0,0,0,0)); m.wr(GR+16*i,bytes(16))
        for i in range(6): m.add(0x5a000000+0x10000*i,0x2000); m.wr(0x5a000000+0x10000*i,r.randbytes(0x2000))
        for i in range(6): m.wr(0xe48a00+128*i,struct.pack('>I',REC+160*i)); m.wr(REC+160*i+48+24,struct.pack('>2I',ND+144*n,0)*2); m.wr(REC+160*i+48+48,bytes(4))
        s.want={}; s.done=[]; s.pdone=[]; s.left=njobs; s.running=0
        s.spe=[p.Spe(m,img,r,i,'spe%d'%i,ext,leave) for i in range(nspe)]; s.T=[x.run() for x in s.spe]; tk=r.choice([400,5000,40000]); [(setattr(x,'tick',tk),setattr(x,'look',lambda:m.w(LAB))) for x in s.spe]
        per=[njobs//adders+(i<njobs%adders) for i in range(adders)]; s.T+=[s.adder(k,c) for k,c in enumerate(per)]+[s.taker(k) for k in range(takers)]+([s.rsx()] if nval else [])
    def rsx(s):
        for v in range(1,s.nval+1):
            for _ in range(s.r.choice([0,20,300,2000])): yield
            s.m.wr(LAB,struct.pack('>I',v))
    def inc(s,a,v=1): yield; s.m.wr(a,struct.pack('>I',s.m.w(a)+v&p.M32))
    def cas(s,a,o,n):
        yield
        if s.m.d(a)==o: s.m.wr(a,struct.pack('>2I',n[0],n[1]&p.M32)); return True
        return False
    def put(s,q,job):
        m=s.m
        while 1:
            yield; h=m.d(FREE); assert h[0],'no free node'; yield; l=m.d(h[0])
            if (yield from s.cas(FREE,h,(l[0],h[1]+1))): break
        x=h[0]; yield; m.wr(x,bytes(4)); yield; m.wr(x+16,job); yield from (() if CL else s.inc(q+48))
        while 1:
            yield; t=m.d(q+32); yield; l=m.d(t[0]); yield
            if m.d(q+32)!=t: continue
            if l[0]: yield from s.cas(q+32,t,(l[0],t[1]+1)); continue
            if (yield from s.cas(t[0],l,(x,l[1]+1))): break
        yield from s.cas(q+32,t,(x,t[1]+1))
        if CL: yield from s.inc(q+48)
    def adder(s,k,n):
        m=s.m; r=s.r
        for i in range(n):
            for _ in range(r.choice([0,0,1,5,30])): yield
            z=r.randrange(s.nt); d=DE+48*z; t=TY+40*z; g=r.choice([0,0,GR+16*r.randrange(3)]); q=r.choice(s.q) if r.random()<.5 else s.q[1]; data=struct.pack('>I',(k<<16)|i)+r.randbytes(68); np=s.ntak and q in (0xe46750,0xe46790,0xe46890) and r.random()<.25; yield from s.inc(d+8); yield from s.inc(t+24)
            if g: yield from s.inc(g)
            yield from s.inc(GL); c=q==s.q[1] and s.nval and r.random()<s.pcond; v=r.randrange(1,s.nval+1) if c else 0; job=struct.pack('>12I',0,0,0,t,g,LAB if c else 0,v,d,i,0x2552200,0xe13740,0xe137c0)+data+(bytes(8) if np else struct.pack('>2I',m.w(t+12),m.w(t+16))); s.want[data]=(d,q); s.val[data]=v; yield from s.put(q,job); s.left-=1
    def taker(s,k):
        m=s.m; r=s.r
        while s.left or m.w(GL):
            q=r.choice((0xe46750,0xe46790,0xe46890)); yield
            if not m.w(q+48): continue
            while 1:
                yield; h=m.d(q+24); yield; t=m.d(q+32); yield; l=m.d(h[0]); yield
                if m.d(q+24)!=h: continue
                if h[0]==t[0]:
                    if not l[0]: h=None; break
                    yield from s.cas(q+32,t,(l[0],t[1]+1)); continue
                yield; job=m.rd(l[0]+16,128)
                if (yield from s.cas(q+24,h,(l[0],h[1]+1))): break
            if not h: continue
            while 1:
                yield; f=m.d(FREE); yield; m.wr(h[0],struct.pack('>I',f[0]))
                if (yield from s.cas(FREE,f,(h[0],f[1]+1))): break
            w=struct.unpack('>32I',job); g,t=w[4],w[3]
            if g: yield from s.inc(g+4); yield from s.inc(g,-1)
            for a,v in ((t+28,1),(t+24,-1),(GL+4,1),(GL,-1),(q+48,-1)): yield from s.inc(a,v)
            s.pdone.append(job[48:120])
            for _ in range(r.randrange(4)): yield
            for a in [GL+4,t+28]+([g+4] if g else []): yield from s.inc(a,-1)
    def go(s,limit=400000):
        r=s.r; T=list(s.T); n=0; burst=r.choice([1,1,2,4,12]); wt=[r.choice([1,1,1,3,.2]) for _ in T]; quiet=0
        while T:
            i=r.choices(range(len(T)),wt)[0]
            for _ in range(r.randrange(burst)+1):
                n+=1
                try: next(T[i])
                except StopIteration: T.pop(i); wt.pop(i); break
            if n>limit: return 'endless'
            if n%16==0 and s.left==0 and s.m.w(GL)==0 and s.m.w(GL+4)==0 and not s.spe[0].stop:
                quiet+=1
                if quiet>30: [setattr(x,'stop',True) for x in s.spe]
        s.n=n; return s.check()
    def check(s):
        m=s.m; got=[j[2] for x in s.spe for j in x.jobs]+s.pdone; e=[]
        if sorted(got)!=sorted(s.want): e.append('jobs %d of %d, different %d'%(len(got),len(s.want),len(set(got)^set(s.want))))
        for x in s.spe:
            for d,a,b,nr,now in x.jobs:
                if s.val.get(b,0)>now: e.append('job ran before its condition was fulfilled')
                if b in s.want and s.want[b][0]!=d: e.append('wrong definition')
        c=[m.w(GL),m.w(GL+4)]+[m.w(q+48) for q in QS]+[m.w(TY+40*i+k) for i in range(6) for k in (24,28)]+[m.w(GR+16*i+k) for i in range(3) for k in (0,4)]
        if any(c): e.append('counters '+str(c))
        L=[]; x=m.w(FREE)
        while x and len(L)<5000: L.append(x); x=m.w(x)
        for q in QS:
            if m.w(q+24)!=m.w(q+32) or m.w(m.w(q+24)): e.append('queue %x not empty'%q)
            L.append(m.w(q+24))
        if sorted(L)!=sorted(s.nodes): e.append('nodes %d of %d'%(len(set(L)),len(s.nodes)))
        for i in range(6):
            if m.w(0xe48a00+128*i) not in [REC+160*k for k in range(6)]: e.append('worker record lost'); break
        return e
def main():
    var=[x for x in sys.argv[1].split(',')]; N=int(sys.argv[2]); seed=int(sys.argv[3]) if len(sys.argv)>3 else 1; im,ext=image(var); bad=0; t=time.time(); C=collections.Counter(); steps_=0
    for i in range(N):
        r=random.Random(seed*100000+i); s=Sys(seed*100000+i,im,ext,nspe=r.choice([1,2,3,4,6]),njobs=r.choice([3,10,20,40]),adders=r.choice([1,2,3]),takers=r.choice([0,0,1,2]),extra=r.choice([3,6,30]),leave=r.choice([0,.02,.2]),nval=r.choice([0,1,1,3]),pcond=r.choice([.2,.5,.9]))
        try: e=s.go()
        except AssertionError as x: e=['STOP: %s'%x]
        steps_+=getattr(s,'n',0)
        for x in s.spe: C.update(x.cnt)
        if e:
            bad+=1
            if bad<6: print('run',i,e)
    if SYM:
        L=sorted((v,k) for k,v in SYM.items() if v>=0x2a00 and k!='end' and not k.startswith('f')); print('  '.join('%s:%d'%(k,p.VIS[v]) for v,k in L)); T=dict((int(x.split(':')[0],16),x) for x in (dis(im,0xa00)+(dis(ext[0],ext[1]) if ext[0] else '')).splitlines() if x[:1]==' ' and ':' in x)
        no=[a for a in range(0x2a00,SYM['cone'],4) if not p.VIS[a]]; print('never reached:',len(no),[T[a].split('\t',2)[2].strip().replace('\t',' ') for a in no][:60])
    print(var,N,'runs, wrong',bad,'| steps',steps_,dict(C),'%.0f s'%(time.time()-t))
if __name__=='__main__': main()
