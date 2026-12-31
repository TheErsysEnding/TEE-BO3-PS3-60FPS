"""pmsim.py: several SPEs with the real machine code of the job kernel (policy module) + a model of the PPE side (adding and taking jobs exactly in the steps of d20128 / 18140 / 965820 / 18434), mixed at every
transfer. A thread gives up control before every MFC command; plain transfers are done at any moment between the command and the wait for their tag, in pieces; getllar / putllc with real reservations (version of the line).
Checks: every job runs exactly once with its own data, all counters end at 0, no node lost or twice, no transfer outside the known memory"""
import re, struct, random, sys, pickle, collections
from mkpm import *
M32=0xffffffff; W=struct.Struct('>4I').unpack; _P=struct.Struct('>4I').pack; P=lambda a,b,c,d:_P(a&M32,b&M32,c&M32,d&M32); s32=lambda v:v-(1<<32) if v>>31 else v
def sp(v): return _P(*[v&M32]*4)
class Mem:
    def __init__(s,snap): s.R={a:bytearray(b) for a,b in pickle.load(open(D+'o/jobmem_%s.pkl'%snap,'rb')).items()}; s.ver=collections.Counter(); s.pg={}; [s.pg.__setitem__(p,a) for a,b in s.R.items() for p in range(a>>12,a+len(b)+4095>>12)]
    def add(s,a,n): s.R[a]=bytearray(n); [s.pg.__setitem__(p,a) for p in range(a>>12,a+n+4095>>12)]
    def rd(s,a,n): b=s.pg.get(a>>12); assert b is not None,'read of unknown memory %x'%a; return bytes(s.R[b][a-b:a-b+n])
    def wr(s,a,d):
        b=s.pg.get(a>>12); assert b is not None,'write to unknown memory %x'%a; s.R[b][a-b:a-b+len(d)]=d
        for l in range(a>>7,a+len(d)-1>>7,1) if 0 else range(a>>7,(a+len(d)-1>>7)+1): s.ver[l]+=1
    def w(s,a): return struct.unpack('>I',s.rd(a,4))[0]
    def d(s,a): return struct.unpack('>2I',s.rd(a,8))
def decode(img,at,ext=b'',extat=0):
    I={}
    for b,a in ((img,at),(ext,extat)):
        if not b: continue
        for l in dis(b,a).splitlines():
            m=re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*(?:#.*)?$',l)
            if m: I[int(m[1],16)]=(m[2],m[3].replace('\t','').split(',') if m[3] else [])
    return I
_c={}; VIS=collections.Counter()
def comp(op,A,pc):
    """one instruction -> function(R, spu) -> new pc or None"""
    g=lambda k:int(A[k][1:]); im=lambda k:int(A[k],0); t=g(0) if A and A[0].startswith('$') and A[0][1:].isdigit() else None
    def ad(k): m=re.match(r'(-?\w+)\(\$(\d+)\)',A[k]); return int(m[1],0),int(m[2])
    if op in ('nop','lnop','hbrr','hbr','hbrp','hbra','dsync','sync','syncc'): return lambda R,s:None
    if op=='il' or op=='ila': v=sp(im(1)); return lambda R,s:R.__setitem__(t,v)
    if op=='ilhu': v=sp(im(1)<<16); return lambda R,s:R.__setitem__(t,v)
    if op=='iohl': v=im(1)&0xffff; return lambda R,s:R.__setitem__(t,P(*[x|v for x in W(R[t])]))
    if op in ('a','sf','and','or','andc','nor','xor','ceq','cgt','clgt','shl','bg','cg'):
        f={'a':lambda x,y:x+y,'sf':lambda x,y:y-x,'and':lambda x,y:x&y,'or':lambda x,y:x|y,'andc':lambda x,y:x&~y,'nor':lambda x,y:~(x|y),'xor':lambda x,y:x^y,'ceq':lambda x,y:-(x==y),'cgt':lambda x,y:-(s32(x)>s32(y)),'clgt':lambda x,y:-(x>y),'shl':lambda x,y:x<<(y&63) if (y&63)<32 else 0,'bg':lambda x,y:int(y>=x),'cg':lambda x,y:x+y>>32}[op]; a,b=g(1),g(2)
        return lambda R,s:R.__setitem__(t,P(*[f(x,y) for x,y in zip(W(R[a]),W(R[b]))]))
    if op in ('ai','sfi','andi','ori','ceqi','cgti','clgti','shli','rotmi','roti'):
        i=im(2); a=g(1); f={'ai':lambda x:x+i,'sfi':lambda x:i-x,'andi':lambda x:x&i,'ori':lambda x:x|i&M32,'ceqi':lambda x:-(x==i&M32),'cgti':lambda x:-(s32(x)>i),'clgti':lambda x:-(x>(i&M32)),'shli':lambda x:x<<i if i<32 else 0,'rotmi':lambda x:x>>-i if -i<32 else 0,'roti':lambda x:(x<<(i&31)|x>>(32-(i&31)))}[op]
        return lambda R,s:R.__setitem__(t,P(*[f(x) for x in W(R[a])]))
    if op in ('addx','sfx'): a,b=g(1),g(2); f=(lambda x,y,z:x+y+(z&1)) if op=='addx' else (lambda x,y,z:y-x-(1-(z&1))); return lambda R,s:R.__setitem__(t,P(*[f(x,y,z) for x,y,z in zip(W(R[a]),W(R[b]),W(R[t]))]))
    if op=='ceqbi': i=im(2)&255; a=g(1); return lambda R,s:R.__setitem__(t,bytes(255 if x==i else 0 for x in R[a]))
    if op=='xorbi': i=im(2)&255; a=g(1); return lambda R,s:R.__setitem__(t,bytes(x^i for x in R[a]))
    if op=='xsbh': a=g(1); return lambda R,s:R.__setitem__(t,b''.join(bytes([255*(R[a][k+1]>>7),R[a][k+1]]) for k in range(0,16,2)))
    if op=='xswd': a=g(1); return lambda R,s:R.__setitem__(t,(lambda w:P(-(w[1]>>31),w[1],-(w[3]>>31),w[3]))(W(R[a])))
    if op=='ceqhi': i=im(2)&0xffff; a=g(1); return lambda R,s:R.__setitem__(t,struct.pack('>8H',*[0xffff*(x==i) for x in struct.unpack('>8H',R[a])]))
    if op=='gb': a=g(1); return lambda R,s:R.__setitem__(t,P(sum((x&1)<<3-k for k,x in enumerate(W(R[a]))),0,0,0))
    if op=='clz': a=g(1); return lambda R,s:R.__setitem__(t,P(*[32-x.bit_length() for x in W(R[a])]))
    if op=='rotqmbii': i=-im(2)&7; a=g(1); return lambda R,s:R.__setitem__(t,(int.from_bytes(R[a],'big')>>i).to_bytes(16,'big'))
    if op in ('cwd','cbd','chd','cdd'):
        o,b=ad(1); n={'cbd':1,'chd':2,'cwd':4,'cdd':8}[op]; pat={1:b'\3',2:b'\2\3',4:b'\0\1\2\3',8:bytes(range(8))}[n]
        def f(R,s): k=(o+W(R[b])[0])&15&-n; c=bytearray(range(16,32)); c[k:k+n]=pat; R[t]=bytes(c)
        return f
    if op in ('rotqby','rotqbyi'):
        a=g(1)
        if op=='rotqbyi': n=im(2)&15; return lambda R,s:R.__setitem__(t,R[a][n:]+R[a][:n])
        b=g(2)
        def f(R,s): n=W(R[b])[0]&15; R[t]=R[a][n:]+R[a][:n]
        return f
    if op=='rotqmbyi': n=-im(2)&31; a=g(1); return lambda R,s:R.__setitem__(t,(bytes(n)+R[a])[:16] if n<16 else bytes(16))
    if op=='shlqbyi': n=im(2)&31; a=g(1); return lambda R,s:R.__setitem__(t,(R[a][n:]+bytes(16))[:16] if n<16 else bytes(16))
    if op=='shufb':
        a,b,c=g(1),g(2),g(3)
        def f(R,s): x=R[a]+R[b]; R[t]=bytes((0 if q>>6==2 else 0xff if q>>5==6 else 0x80 if q>>5==7 else x[q&31]) for q in R[c])
        return f
    if op=='selb': a,b,c=g(1),g(2),g(3); return lambda R,s:R.__setitem__(t,P(*[z&y|~z&x for x,y,z in zip(W(R[a]),W(R[b]),W(R[c]))]))
    if op=='fsm': a=g(1); return lambda R,s:R.__setitem__(t,(lambda v:P(*[-(v>>3-i&1) for i in range(4)]))(W(R[a])[0]))
    if op=='fsmbi': v=im(1); q=bytes(255*(v>>15-i&1) for i in range(16)); return lambda R,s:R.__setitem__(t,q)
    if op in ('lqd','stqd'):
        o,b=ad(1)
        if op=='lqd': return lambda R,s:R.__setitem__(t,s.lrd(o+W(R[b])[0]))
        return lambda R,s:s.lwr(o+W(R[b])[0],R[t])
    if op=='lqx': a,b=g(1),g(2); return lambda R,s:R.__setitem__(t,s.lrd(W(R[a])[0]+W(R[b])[0]))
    if op in ('lqr','lqa'): q=int(A[1],0); return lambda R,s:R.__setitem__(t,s.lrd(q))
    if op in ('stqr','stqa'): q=int(A[1],0); return lambda R,s:s.lwr(q,R[t])
    if op in ('br','bra'): q=int(A[0],0); return lambda R,s:q
    if op=='brsl': q=int(A[1],0); l=P(pc+4,0,0,0); return lambda R,s:(R.__setitem__(t,l),q)[1]
    if op=='brz': q=int(A[1],0); return lambda R,s:None if W(R[t])[0] else q
    if op=='brnz': q=int(A[1],0); return lambda R,s:q if W(R[t])[0] else None
    if op=='brhz': q=int(A[1],0); return lambda R,s:None if W(R[t])[0]&0xffff else q
    if op=='brhnz': q=int(A[1],0); return lambda R,s:q if W(R[t])[0]&0xffff else None
    if op=='bi': return lambda R,s:W(R[t])[0]&0x3fffc
    if op=='bisl': a=g(1); l=P(pc+4,0,0,0); return lambda R,s:(lambda q:(R.__setitem__(t,l),q)[1])(W(R[a])[0]&0x3fffc)
    if op=='biz': a=g(1); return lambda R,s:None if W(R[t])[0] else W(R[a])[0]&0x3fffc
    if op=='binz': a=g(1); return lambda R,s:W(R[a])[0]&0x3fffc if W(R[t])[0] else None
    if op=='heqi':
        a=g(1); i=im(2)
        def f(R,s): assert s32(W(R[a])[0])!=i,'halt at %x'%pc
        return f
    if op=='wrch': c=int(A[0][3:]); a=g(1); return lambda R,s:s.wrch(c,W(R[a])[0],pc)
    if op=='rdch': c=int(A[1][3:]); return lambda R,s:R.__setitem__(t,P(s.rdch(c),0,0,0))
    def bad(R,s): raise Exception('instruction %x %s %s'%(pc,op,A))
    return bad
class Spe:
    """one SPE. run() is a generator: it yields before every MFC command and while it waits"""
    def __init__(s,mem,img,rnd,num,name,ext=(b'',0),leave=0.0,work=3):
        s.m,s.img,s.rnd,s.num,s.name,s.ext=mem,img,rnd,num,name,ext; key=(img,ext); s.I=_c.get(key)
        if s.I is None: J=decode(img,0xa00,*ext[:2]); s.I=_c[key]={a:comp(o,A,a) for a,(o,A) in J.items()}
        s.ls=bytearray(rnd.randbytes(0x40000)); s.leave=leave; s.work=work; s.jobs=[]; s.cnt=collections.Counter(); s.n=0; s.stop=False; s.idle=0; s.tick=400; s.look=lambda:0
    def lrd(s,a): a&=0x3fff0; return bytes(s.ls[a:a+16])
    def lwr(s,a,b): a&=0x3fff0; assert a>=0xa00,'write to the SPURS kernel %x'%a; s.ls[a:a+16]=b
    def wrch(s,c,v,pc):
        s.ch[c]=v
        if c==21: s.want=('mfc',pc)
        elif c==23: s.want=('tag',pc)
    def rdch(s,c):
        if c==8: s.dec-=s.rnd.randrange(1,s.tick); return s.dec&M32
        if c==27: return s.atom
        if c==11: return 0
        if c==0: s.want=None; return 0x400
        return s.ch.get(22,0)
    def flush(s,ls=None,n=0):
        """all transfers that are on their way are done now"""
        q=s.pend; s.pend=[]; s.rnd.shuffle(q)
        for x in q: s.piece(x)
    def piece(s,x):
        k,ls,ea,n,tg=x
        if k=='get': s.ls[ls:ls+n]=s.m.rd(ea,n)
        else: s.m.wr(ea,bytes(s.ls[ls:ls+n]))
    def mfc(s):
        c=s.ch[21]&0xff; ls,ea,n=s.ch[16]&0x3ffff,s.ch[18],s.ch[19]; s.cnt['%x'%c]+=1
        if c in (0x40,0x20):
            tg=s.ch[20]; assert 0<=tg<32 and n<=16384
            assert (n%16==0 and ls%16==0 and ea%16==0) or (n in (1,2,4,8) and ls%16==ea%16 and ea%n==0),(hex(ls),hex(ea),n); a=ea; g=1023 if n>=1024 else 127
            if n>=1024: s.cnt['big']+=1; s.cnt['tag %d'%tg]+=1
            while a<ea+n: e=min((a|g)+1,ea+n); s.pend.append(('get' if c==0x40 else 'put',ls+a-ea,a,e-a,tg)); a=e
            s.rnd.shuffle(s.pend)
        elif c==0xd0: ea&=~127; assert ls%128==0; s.ls[ls:ls+128]=s.m.rd(ea,128); s.res=(ea,s.m.ver[ea>>7]); s.atom=4
        elif c==0xb4:
            ea&=~127
            if s.res and s.res==(ea,s.m.ver[ea>>7]): s.m.wr(ea,bytes(s.ls[ls:ls+128])); s.atom=0; s.cnt['putllc ok']+=1
            else: s.atom=1; s.cnt['putllc lost']+=1
            s.res=None
        else: raise Exception('MFC %x'%c)
    def run(s):
        while 1:                                                 # SPURS: loads the kernel, starts it, it ends when SPURS wants the SPE for something else
            s.ls[0xa00:0xa00+len(s.img)]=s.img
            if s.ext[0]:                                         # ext = (code, address in the local store [, address in main memory: the loader of the kernel has to fetch it])
                if len(s.ext)==2: s.ls[s.ext[1]:s.ext[1]+len(s.ext[0])]=s.ext[0]
                else: s.ls[0x2a00:0x3800]=s.rnd.randbytes(0xe00); s.isnew=False
            s.ls[0x1c0:0x1f0]=_P(0,0,s.num,0)+_P(0,0,0,1)+_P(0x100,0x108,0,0); s.ls[0x170:0x180]=bytes(16); s.ls[0x210:0x220]=bytes(16)      # number of the SPE, number of the workload, functions of SPURS, no trace
            s.R=[bytes(s.rnd.randbytes(16)) for _ in range(128)]; R=s.R; R[1]=sp(0x3ffb0); R[0]=sp(0x80); R[3]=sp(0x100); R[4]=P(0,0xe48a00,0,0); s.ch={}; s.pend=[]; s.res=None; s.atom=0; s.want=None; s.dec=1<<30; pc=0xa10; I=s.I; s.out=False
            yield 'start'
            while 1:
                if pc==0x4000:                                  # the job program
                    b=bytes(s.ls[0x3f80:0x4000]); w=struct.unpack('>32I',b); s.jobs.append((w[7],w[1],b[48:120],w[8],s.look())); assert w[30],'job without a program'; pr=W(s.lrd(0x2950))[0]; assert pr==w[30],'wrong program %x %x'%(pr,w[30]); assert not s.pend,'transfers on their way at the start of the job'; z=w[31]+15&-16; assert bytes(s.ls[0x4000:0x4000+z])==s.m.rd(w[30],z),'program not complete'
                    s.cnt['jobs']+=1; s.idle=0
                    for _ in range(s.rnd.randrange(s.work+1)): yield 'job'
                    for r in range(2,80): R[r]=bytes(s.rnd.randbytes(16))
                    R[3]=sp(0); pc=W(R[0])[0]&0x3fffc; continue
                if pc==0x108:                                   # cellSpursModulePollStatus
                    s.cnt['spurs']+=1; yield 'spurs'; out=s.stop or s.rnd.random()<s.leave
                    for r in range(2,80): R[r]=bytes(s.rnd.randbytes(16))
                    R[3]=P(*([2,2,2,2] if out else [1,1,1,1])); pc=W(R[0])[0]&0x3fffc; continue
                if pc==0x100: s.cnt['out']+=1; break             # the kernel gives the SPE back
                if pc==0x1838: s.cnt['rounds']+=1
                if pc>=0x2a00 and len(s.ext)==3 and not s.isnew: s.isnew=True; assert bytes(s.ls[0x2a00:0x2a00+len(s.ext[0])])==s.ext[0],'new code not there'; s.cnt['fetched']+=1
                if pc==0x1b9c: s.idle+=1
                s.n+=1; VIS[pc]+=1; q=I[pc](R,s); pc=pc+4 if q is None else q
                if s.want:
                    k,a=s.want; s.want=None
                    if k=='mfc':
                        yield 'mfc'
                        if s.pend and s.rnd.random()<.5: s.piece(s.pend.pop())
                        s.mfc()
                        if s.pend and s.rnd.random()<.3: yield 'dma'; s.piece(s.pend.pop())
                    else:
                        assert s.ch[23]==2 and s.ch[22]
                        while 1:
                            q=[x for x in s.pend if s.ch[22]>>x[4]&1]
                            if not q: break
                            x=s.rnd.choice(s.pend if s.rnd.random()<.3 else q); s.pend.remove(x); s.piece(x)
                            if s.rnd.random()<.5: yield 'dma'
            assert not s.pend; yield 'out'
            if s.stop: return
