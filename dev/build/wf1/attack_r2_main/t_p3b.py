"""p3 of r2_main: pad function 58c8c0 with random lists, old and new; r2, callee-saved registers, all memory; status question with a running clock"""
import sys, struct, random, collections, json; sys.argv=['x']; from tst import *
J=json.load(open('@BO3@/build/wf1/r2_main/p3/live.json')); json.dump(J,open('bld/p3.json','w')); B_,V_=build('@BO3@/build/wf1/attack_r2_main/bld/p3.json'); R=random.Random(9); M32=0xffffffff
m=mach('fire','main',B_,()); P=[(a,w) for a,w in V_['3']]; OLD=[(a,m.r32(a)) for a,w in P]; print([('%x'%a,'%08x'%w) for a,w in P]); toc=m.regs.r[2]
st=[0]*7; dat={}; log=[]; act=[0]
def info(m): p=m.regs.r[3]&M32; log.append('info'); m.write(p,struct.pack('>3I',7,sum(x&1 for x in st),0)+b''.join(struct.pack('>I',x) for x in st)+bytes(28)+struct.pack('>7I',*[dat['t',j] for j in range(7)])); m.regs.r[2]=0x1234; return act[0]
def data(m):
    i,p=m.regs.r[3]&M32,m.regs.r[4]&M32; log.append(('data',i)); m.regs.r[2]=0x1234
    if not st[i]&1: return 0x80121107-(1<<32)
    m.write(p,dat[i]); return dat['r',i]
def sett(m): log.append(('set',m.regs.r[3]&M32,m.regs.r[4]&M32)); m.regs.r[2]=0x1234; return 0
# the import stubs store r2 themselves; here they are replaced, so store it as they do
def wrap(f):
    def g(m): m.w32((m.regs.r[1]&M32)+40,0,toc&M32); return f(m)
    return g
for a,f in ((0xa39c94,info),(0xa39c74,data),(0xa39c54,sett)): m.hook(a,py=wrap(f),args=0,log=False)
m.keep(); bad=0; C=collections.Counter(); S0=0x21185f8
for t in range(700):
    for j in range(7): st[j]=R.choice((0,0,1,1,2,3)); dat['t',j]=R.choice((0,0,1,3)); dat[j]=struct.pack('>I',R.choice((0,0,8,24)))+bytes(R.getrandbits(8) for _ in range(128)); dat['r',j]=R.choice((0,0,0,-1))
    s0=bytes(R.getrandbits(8) if R.random()<.5 else 0 for _ in range(4*84)); act[0]=0; res=[]; first=R.random()<.5; old2=[R.choice((0,1,2,3)) for _ in range(7)]
    if not first:
        for j in range(7): st[j]&=~0 if old2[j]&1 else ~1      # a pad that is not in the remembered list does not exist yet
    for on in (0,1):
        m.reset(); log.clear()
        for a,w in (P if on else OLD): m.poke(a,struct.pack('>I',w))
        m.poke(S0,s0); m.poke(0x2c96040,bytes(160)); m.w32(0x2118748,0,0,0)
        if not first: m.poke(0x2c96050,struct.pack('>I',5000000+t*7|1)+bytes(4)+struct.pack('>3I',7,1,0)+struct.pack('>7I',*old2)+bytes(56))          # list out of the memory of pad_info
        m.option('tb',5000000+t*7+20); m.option('cleanstack',1); r=m.call(0x58c8c0,check=False,limit=300000); ig={a+i for a,_ in P for i in range(4)}
        L=old2 if not first else st; res.append((r.stop,r.regs.r[2]&M32,tuple(r.abi or ()),{a+i:c for a,o,b in m.changed() for i,c in enumerate(b) if a+i not in ig},[x for x in log if x[0]!='data' or L[x[1]]&1])); C['data %s'%('new' if on else 'old')]+=sum(x[0]=='data' for x in log)
    if res[0]!=res[1]:
        bad+=1
        if bad<5: print('DIFFERENT',t,first,st[:4],old2[:4],res[0][:3],res[1][:3],res[0][4],res[1][4],['%x'%k for k in set(res[0][3])|set(res[1][3]) if res[0][3].get(k)!=res[1][3].get(k)][:9])
    C['r2 kept']+=res[1][1]==toc&M32
print('pad lists 700 different',bad,dict(C)); m.close()
