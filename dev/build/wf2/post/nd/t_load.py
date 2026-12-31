"""t_load.py [r20|fire] [fx3]: the loader (ndz_end) in the interpreter: exactly the passes of our eight programs are exchanged (program + picture number), nothing else; marks as in fx's loader; list of the foreign materials; second run changes nothing; off = everything back; broken surroundings = nothing"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *
sn=next((a for a in A if a in ('r20','fire','r20c')),'fire'); fx3='fx3' in A; S=Snap(sn); u=S.u32; P=Pools(S); m=machine(sn,fx3)
name={x:S.cs(u(x),60) for x in P.items(7)}; own={x:ITEMS+16*ROLE.index(n.split('#')[1][:8]) for x,n in name.items() if n.startswith('effect_simple.hlsl#') and n.split('#')[1][:8] in ROLE}
want={}; left=collections.Counter(); sets=set(); np_=0
for ts in P.items(9):
    for t,p in P.passes(ts):
        q=[(a,v,n) for a,v,n in P.args(p) if v>>16==0x0501 and n==0x14]
        if not q: continue
        x=u(p+8)
        if x in own: assert len(q)==1 and q[0][1]==0x05010001,(hex(p),q); want[p+8]=own[x]; want[q[0][0]+4]=0x15; np_+=1
        else: left[name.get(x,'?')]+=1; sets.add(ts)
fm=[g for g in P.items(6) if u(g+24) in sets]; print(sn,'expected: %d passes with our programs, %d foreign passes with the copy, %d foreign materials'%(np_,sum(left.values()),len(fm)))
def words(ch):
    R={}
    for a,o,n in ch:
        b=a&~3; e=a+len(n)+3&~3; N=m.read(b,e-b)
        for i in range(0,e-b,4): R[b+i]=struct.unpack_from('>I',N,i)[0]
    return R
def st(): return m.r32(WK,16)
def split(ch):
    W=words(ch); return {a:v for a,v in W.items() if not (WK<=a<WK+NW or 0x2c96100<=a<0x2c96300)}
r=m.call(sym['.ndz_end']); assert not r.abi and r.stop=='ret',(r,r.abi); w=st(); print('run 1: %d instructions; counters'%r.n,[x if x<100000 else hex(x) for x in w]); D=split(m.changed())
MC={}                                                                       # words of the material constant
for g in P.items(6):
    c=u(g+32)
    for k in range(u(g+20)>>4&63 if c else 0):
        if u(c+32*k)==0x5daffd11: MC[c+32*k+16]=g
got={a:v for a,v in D.items() if not any(a-4*i in MC for i in (1,2,3))}; mk={a:v for a,v in D.items() if a not in got}; TW=[a for a,v in mk.items() if v==0x40000000]; print('marks w = 2:',len(TW),'all of them w:',all(a-12 in MC for a in TW),'| w = 1 left:',sum(v==0x3f800000 and a-12 in MC for a,v in mk.items())); mk={a:(0x3f800000 if a in TW else v) for a,v in mk.items()}
print('exchanged words right:',got==want,len(got),'| extra',{hex(a):hex(v) for a,v in got.items() if want.get(a)!=v} if got!=want else 0,'| missing',[hex(a) for a in want if a not in got][:5])
L=m.r32(WK+96,128); n=w[12]; print('foreign materials in the list right:',sorted(L[:2*n:2])==sorted(fm),n,'| places not yet looked up:',set(L[1:2*n:2])=={0xffffffff})
tb=m.read(0x2c96100,512); key=lambda k:(k>>7^k>>17)&511; print('table of the shortener: ours are 1:',all(tb[key(m.r32(ITEMS+16*k+4))]==1 for k in range(8)),'| others changed:',[i for i in range(512) if tb[i]!=S.rd(0x2c96100,512)[i] and i not in [key(m.r32(ITEMS+16*k+4)) for k in range(8)]] if S.ok(0x2c96100,512) else '-')
# the marks: the same as fx's loader (tested with an own evaluation)
B='@BO3@/build/wf2/fx/pd/part/'; fj=json.load(open(B+'part_fxp4.json')); m2=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); f2=symbols(B+'fxp.elf'); m2.write(STUB,S2.rd(STUB,0x90)); m2.write(0xdc8400,S2.rd(0xdc8400,32)); a=int(fj['at'],16); b2=open(B+'fxp.bin','rb').read(); m2.write(a,b2); q=int(fj['work'],16); m2.map(q,0x1000); m2.write(q,bytes(48)); r2=m2.call(f2['.fxp_end']); w2=m2.r32(q,12); m2k={a:m2.read(a,16) for a in MC}; print("fx's loader:",[x if x<100000 else hex(x) for x in w2],'| marks the same:',all(m.read(a,12)==m2k[a][:12] and m.r32(a+12)==({0x3f800000:0x40000000}.get(*[struct.unpack('>I',m2k[a][12:])[0]]*2)) for a in MC),len(MC),'materials | counters the same:',[w2[i] for i in (4,5,6,8)]==[w[i] for i in (4,5,6,8)]); m2.close()
s={a:m.read(a,len(n)) for a,o,n in m.changed()}; t0=st(); r=m.call(sym['.ndz_end']); w=st(); bad=[hex(a) for a,b in s.items() if m.read(a,len(b))!=b and not WK<=a<WK+NW]; D2=split(m.changed()); print('run 2: exchanged %d (0 = nothing to do), changed %d words; everything else the same: %s, list %d'%(w[2],len(bad),D2==D,w[12]))
r=m.call(sym['.ndz_test'],1); assert not r.abi; w=st(); D3=split(m.changed()); print('off: taken back %d; words different from the start except marks: %d | passes with the copy: %d'%(w[2],len([a for a in D3 if not any(a-4*i in MC for i in (1,2,3))]),w[9]),'list',w[12])
r=m.call(sym['.ndz_test'],0); w=st(); print('on again: %d, the same as before: %s'%(w[2],split(m.changed())==D))
def wr(a,b): UN.append((a,m.read(a,len(b)))); m.write(a,b)
def w4(a,v): wr(a,struct.pack('>I',v))
UN=[]
def case(t,f,exp):
    m.reset(); f(); m.call(sym['.ndz_end']); w=st(); g=(w[3],w[2],w[9],w[12]); print('  %-44s programs %d, passes %d, still with the copy %d, foreign materials %d  %s'%(t,*g,'right' if g==exp else 'WRONG, expected %s'%(exp,)))
    m.reset()
    while UN: m.write(*UN.pop())
x0=[x for x in own if ROLE[(own[x]-ITEMS)//16]=='84eaf22a'][0]; t0=m.r32(x0+4); n0=sum(1 for a in want if want[a]==own[x0]); mt=lambda c:sum(1 for g in P.items(6) if any(c(u(p+8)) and any(v>>16==0x0501 and n==0x14 for _,v,n in P.args(p)) for _,p in P.passes(u(g+24))))
allf=mt(lambda x:True); no0=mt(lambda x:x not in own or x==x0)
case('nothing special',lambda:0,(8,32,73,len(fm))); case('one bit of 84eaf22a wrong',lambda:wr(t0+100,bytes([m.read(t0+100,1)[0]^1])),(7,32-n0,73+n0,no0)); case('shortener off',lambda:wr(0xdc8404,bytes(4)),(8,0,105,allf)); case('no shortener',lambda:wr(STUB,bytes(0x90)),(8,0,105,allf)); case('switched off before the first file',lambda:w4(WK,1),(8,0,105,allf))
case('another size of the technique sets',lambda:w4(0x14f2780+24*9+4,0xa4),(8,0,0,65)); case('length word of 84eaf22a different',lambda:w4(x0+12,m.r32(x0+12)+0x10000),(7,32-n0,73+n0,no0)); case('again nothing special',lambda:0,(8,32,73,len(fm)))
# after another file: a second batch brings a pass with the game's words again
m.call(sym['.ndz_end']); p0=min(a for a in want if want[a]!=0x15); m.poke(p0,struct.pack('>I',u(p0))); i=[a for a,v,n in P.args(p0-8) if v>>16==0x0501 and n==0x14][0]; m.poke(i+4,struct.pack('>I',0x14)); m.call(sym['.ndz_end']); w=st(); print('one pass loaded anew: exchanged',w[2],'everything as before:',split(m.changed())==D)
if 'cost' in A: m.reset(); m.option('mode',2); r=m.call(sym['.ndz_end']); print('cost of a run: %.2f ms'%(r.cyc/3.2e6))
m.close()
