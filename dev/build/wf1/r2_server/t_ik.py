"""t_ik.py: the short way of 68c7cc against the original: every object of both snapshots, as it is and with changed fields (times, flags, numbers, entity types)"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, mk, collections, struct, random; random.seed(5)
code,sym=mk.build('ik',0xd3ed00); tot=0
for snap in ('fire','r20c'):
    for who in ('server','main'):
        m=sv.mk(snap,who=who); m.write(0xd3ed00,code); m.keep(); time=m.r32(0x22c7bcc)
        O=[]; base=0x22d8420%160
        raw=m.read(0x22c0000,0x60000)
        for a in range(0x22c0000+(base-0x22c0000)%160,0x2320000-160,160):
            q=raw[a-0x22c0000:a-0x22c0000+160]; mod,=struct.unpack_from('>I',q,8); num,=struct.unpack_from('>H',q,148); n=q[154]
            if num and 0x1000000<=mod<0x40000000 and 0<n<=32: O.append(a)
        st=collections.Counter()
        def probe(m,o):
            q=m.read(o,160); f,=struct.unpack_from('>H',q,156); return ('server' if f&1 or q[155]>127 else 'client',f&128 and 'off', f&8 and 8, f&16 and 16)
        for o in O: st[probe(m,o)]+=1
        print(snap,who,'time',time,'objects',len(O),dict(st))
        C=[{'args':(o,)} for o in O]; cg=m.r32(0xf373f4); t=m.r32(0xf373fc) if cg else 0; G0={0x22c7bcc:m.read(0x22c7bcc,4),0x2830f38:m.read(0x2830f38,1)}
        if cg: G0.update({cg:m.read(cg,4),cg+0x80000+60368:m.read(cg+0x80000+60368,4),cg+0x80000+60336:m.read(cg+0x80000+60336,4)})
        for o in O:
            q=m.read(o,160); f,=struct.unpack_from('>H',q,156); num,=struct.unpack_from('>H',q,148); ik,=struct.unpack_from('>I',q,4)
            G=dict(G0); G.update({o+148:q[148:150],o+155:q[155:156],o+4:q[4:8]})
            if ik and not m.mapped(ik,1360): ik=0
            if ik: G.update({ik:m.read(ik,2),ik+2:m.read(ik+2,2),ik+4:m.read(ik+4,1)})
            for k in range(24):
                M=dict(G)
                if random.random()<.6: M[o+156]=struct.pack('>H',f^random.choice((0,1,8,16,24,128,136,9,17)))
                if random.random()<.15: M[o+148]=struct.pack('>H',random.choice((0,1,num+1,num-1,1024,1025,0x8000,0xffff))&0xffff)
                if random.random()<.2: M[o+155]=bytes([random.choice((0,1,255,128,2))])
                if ik and random.random()<.5: M[ik+1356]=struct.pack('>I',time+random.choice((-1,0,1,-100,100)) & 0xffffffff)
                if ik and random.random()<.1: M[ik+random.choice((0,2))]=struct.pack('>H',random.choice((0,1,num,num-1)))
                if ik and random.random()<.1: M[ik+4]=bytes([random.choice((0,1,255))])
                if random.random()<.1: M[0x22c7bcc]=struct.pack('>I',time+random.choice((50,-50,500)))
                if random.random()<.02: M[0x2830f38]=b'\0'
                if random.random()<.03: M[o+4]=b'\0\0\0\0'
                n=(num-1)&0xffff
                if n<1024 and random.random()<.3: M[0x17bb2e8+n*848+359]=bytes([random.choice((1,18,0,2,17))])
                if n<1024 and random.random()<.2: M[0x17bb2e8+n*848+472]=struct.pack('>I',random.choice((0,1)))
                if cg and random.random()<.1: M[cg]=struct.pack('>I',n)
                if cg and random.random()<.1: M[cg+0x80000+60368]=struct.pack('>I',random.choice((0,2,4,6)))
                if cg and random.random()<.1: M[cg+0x80000+60336]=struct.pack('>I',n)
                if t and n<1024 and random.random()<.3: M[t+n*1592+951]=bytes([random.choice((1,18,0))])
                if t and n<1024 and random.random()<.2: M[t+n*1592+672]=struct.pack('>I',random.choice((0,31,32,33,0xffffffff)))
                C.append({'args':(o,),'mem':M})
        cmp0=m.compare; BF=[0]
        def cmp(*a,**k):
            d=cmp0(*a,**k)
            if d and m.last[0].stop!='ret' and m.last[1].stop!='ret': BF[0]+=1; return []
            return d
        m.compare=cmp
        n,bad=m.check(0x68c7cc,sym['ik_ask'],C); tot+=n; print('   cases',n,'different',bad,'both end in a fault',BF[0])
        # how many of the unchanged calls take the short way
        k=0
        def slow(m): 
            global S; S+=1; return 'original'
        m.hook(0x68c7d0,py=slow,log=False); res=collections.Counter()
        for o in O: S=0; r=m.call(sym['ik_ask'],o,check=False); res[(r.stop,r.regs.r[3]&0xffffffff,'slow' if S else 'short',r.n if not S else 0)]+=1
        print('   unchanged:',dict(res)); m.close()
print('all cases',tot)
