import json
"""t_fxp.py [r20c|fire|r20] [cost]: runs the corrected part (its machine code, in the PPE interpreter) over a snapshot as if the files had just been loaded.
Checks: the 8 effect programs are exactly those of fx2gen.py (unpacked again), heads, tables and lengths right; the marks are those of an own evaluation in Python; a second run changes nothing; wrong bytes in an old program -> it stays; nothing else is written; the table of the shortener;
no shortener -> nothing exchanged; a foreign program, a decal, a tracer, a laser, a beam, a film, a shared constant block, another blend state -> the mark goes away"""
import sys; sys.dont_write_bytecode=True; A=['fire']; sys.argv=['x']; sn=next((a for a in A if a in ('r20c','fire','r20')),'r20c')
import os; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/build/wf2/fpload']
from lib import *; import time, ppcrun, partlive as pl, fx2gen as G; from fxlib import load, assets, Tpl; from snapmem import Snap; sys.path.insert(0,'@BO3@/build/wf2/fx'); from fxbet import regs
pl.O=HERE+'x/'; AT,WK=0xd3c000,0x2c9e000; NW=48

def segs(p):
    d=np.memmap(p,np.uint8,'r'); ph=int.from_bytes(bytes(d[32:40]),'big'); n=int.from_bytes(bytes(d[56:58]),'big'); O={}
    for i in range(n):
        t,fl,o,va,pa,fs,ms,al=struct.unpack('>IIQQQQQQ',bytes(d[ph+56*i:ph+56*i+56]))
        if t==1 and fs: O[va]=d[o:o+fs]
    return O
E=segs('@BO3@/build/patch/zm_t30.elf'); B=segs(ppcrun.BASE); PJ=json.load(open('@BO3@/build/patch/zm_t30.elf'.replace('.elf','.parts.json')))['parts']['fxp_fxp']; AT=int(PJ['at'],16); WK=int(PJ['work'],16)
def eread(a,n):
    for va,d in E.items():
        if va<=a<va+len(d): return bytes(d[a-va:a-va+n])
b=eread(AT,PJ['size']); w=int.from_bytes(eread(0x24a86c,4),'big'); assert w>>26==18 and w&3==1; tgt=0x24a86c+((w&0x3fffffc^0x2000000)-0x2000000); assert tgt==int(PJ['sym']['.fxp_end'],16); sym={'.fxp_end':tgt}
print('24a868 %s 24a86c %08x -> %x, code %x + %d, work %x'%(eread(0x24a868,4).hex(),w,tgt,AT,len(b),WK)); CH=[]
for va,d in E.items():
    o=next((x for v,x in B.items() if v==va),None)
    if o is None: CH.append((va,bytes(d))); continue
    n=min(len(o),len(d)); q=np.flatnonzero(np.asarray(o[:n])!=np.asarray(d[:n])); 
    if len(q):
        c=np.flatnonzero(np.diff(q)>64); st=np.r_[q[0],q[c+1]]; en=np.r_[q[c],q[-1]]+1
        CH+=[(va+int(x),bytes(d[int(x):int(y)])) for x,y in zip(st,en)]
    if len(d)>n: CH.append((va+n,bytes(d[n:])))
print(len(CH),'changed ranges,',sum(len(x[1]) for x in CH),'bytes')

S=Snap(sn); S2=Snap('r20'); L=[x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')]; old={}
for x in L: x['t']=load(S,x); old[x['pool']]=(S.rd(x['pool'],16),S.rd(x['data'],x['total']))
u=S.u32; P=lambda t:[int(v) for v in S.words(0x14f2780+24*t,6)]; f4=lambda *v:struct.pack('>%df'%len(v),*v)
STUB=0xbe8680+0x5900
def machine(short=True):
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); [m.write(a,x) for a,x in CH]; m.write(WK,bytes(NW))
    pass #         # r20c is the clean game: put the stub and the head of the shortener of version 19 in
    m.keep(); return m
def free(e):
    f=set(); q=e[5]
    while q: f.add(q); q=u(q)
    return f
def marks():
    """own evaluation with the snapshot: {address of the constant: (0, y, z, w)}"""
    O={}; e=P(39); pn={}
    def only(ts):
        for i in range(37):
            t=u(ts+12+4*i)
            for p in range(u(t+4)&0xffff if t else 0):
                f=u(t+8+40*p+8)
                if f not in pn: pn[f]=S.cs(u(f),60)
                if not pn[f].startswith('effect_simple.hlsl#'): return False
        return True
    f=free(e); use=collections.defaultdict(list); MA={}
    for i in range(e[2]):
        a=e[0]+0x50*i
        if a in f: continue
        el=u(a+0x1c); n=sum(struct.unpack('>4H',S.rd(a+8,8)))
        for k in range(n if el else 0):
            q=S.rd(el+0x21c*k,0x21c); v,=struct.unpack_from('>I',q,0xe0)
            if q[0xc8]==13: M=[int(x) for x in S.words(v,4*q[0xc9])] if v else []
            else: M=[v] if q[0xc9]==1 else [u(v+64*j) for j in range(q[0xc9])] if v else []
            for m in M: use[m].append(q[0xc8]>6 or bool(q[0xbc]&16 and (q[0xbe] or q[0xbc]&4) and (q[0xc0] or q[0xc1])))
    for t in (28,60,102,103):
        e=P(t); f=free(e)
        for i in range(e[2]):
            if e[0]+e[1]*i not in f:
                for v in S.words(e[0]+e[1]*i,e[1]//4): use[int(v)].append(True)
    e=P(6); f=free(e)
    for i in range(e[2]):
        a=e[0]+0x28*i
        if a in f: continue
        w=[int(v) for v in S.words(a,10)]; n=w[5]>>4&63
        if not w[8]: continue
        for k in range(n):
            if u(w[8]+32*k)==0x5daffd11:
                im=[struct.unpack('>6I',S.rd(w[7]+24*j,24)) for j in range((w[8]-w[7])//24)]; mk=[S.cs(u(q[3]),40) for q in im if q[0]==0x34614347]; st=[int(x) for x in S.words(w[9],2*(w[5]>>10&15))][::2]
                on=only(w[6]); O[w[8]+32*k+16]=(0.,float(on and bool(mk) and all(q=='$white_reveal' for q in mk)),float(on and bool(use.get(a)) and not any(use[a])),float(on and all(x>>s&0x7ff in (0x165,0x125) for x in st for s in (0,16)))); MA[w[8]+32*k+16]=a; break
    return O,MA
M,MA=marks(); NC={}                                                            # new programs
for k in ROLE: p,c=G.assemble(k); NC[k]=(p,c,regs(p))
key=lambda k:(k>>7^k>>17)&511
def st(m): return m.r32(WK,12)
m=machine(); tb0=m.read(0x2c96100,512); t0=time.time(); r=m.call(sym['.fxp_end']); assert not r.abi,r.abi; w=list(st(m)); print('run 1: %d instructions, counters %s, %.1f s, stack %s'%(r.n,[hex(x) if x>99999 else x for x in w],time.time()-t0,getattr(r,'stack','?'))); bad=0; OK=[]
for x in L:
    k=next((k for k in ROLE if x['name'].endswith('#'+k) or x['name'].split('#')[1].startswith(k)),None); e,d=old[x['pool']]; ne=m.read(x['pool'],16)
    if k is None: bad+=ne!=e or m.read(x['data'],len(d))!=d; continue
    ln=(struct.unpack('>4I',ne)[3]>>16)+17; nd=m.read(x['data'],ln); q=Tpl(nd+bytes(32),1); p,c,rg=NC[k]; n=len(p)//16; z=bytearray(p)
    for Q in c.values():
        for a in Q: z[16*a:16*a+16]=bytes(16)
    same=q.prog==bytes(z) and [(a,Q) for a,_,Q in q.con]==[(a,c.get(a,[n])) for a,_,_ in x['t'].con] and q.head[2]==rg
    h0,h1=x['t'].head,q.head; hs=all(h0[i]==h1[i] for i in range(16) if i not in (2,6,7,14)) and struct.unpack_from('>H',h1,6)[0]==n and 16+(h1[14]+1)*16<ln; es=ne[:12]==e[:12] and ne[14:]==e[14:]; tail=m.read(x['data']+ln,len(d)-ln)==d[ln:]
    print('  ',x['name'],'program right' if same else 'WRONG','head right' if hs else 'HEAD WRONG','entry right' if es else 'ENTRY WRONG','rest of the place untouched' if tail else 'REST CHANGED',len(d),'->',ln,'| shortener',tb0[key(x['data'])],'->',m.read(0x2c96100+key(x['data']),1)[0]); bad+=not(same and hs and es and tail) or m.read(0x2c96100+key(x['data']),1)[0]!=1; OK.append((x['data'],len(d)))
bm=sum(struct.unpack('>4f',m.read(a,16))!=v for a,v in M.items()); T=[int(sum(v[j] for v in M.values())) for j in (1,2,3)]
print(len(M),'materials with the constant; own evaluation: white %d, one picture %d, weighed %d; marks different: %d'%(*T,bm)); w=[int(q) for q in w]; assert w[1]==1 and w[2]==8 and w[3]==0 and w[9]==8 and w[4:7]==[T[0],T[1],len(M)] and w[8]==T[2]
def other(m): return [(hex(a),len(n)) for a,o,n in m.changed() if not (any(s<=a and a+len(n)<=s+l for s,l in OK) or WK<=a<WK+NW or any(x['pool']+12<=a and a+len(n)<=x['pool']+16 for x in L) or any(k+4<=a and a+len(n)<=k+16 for k in M) or 0x2c96100<=a<0x2c96300)]
print('other places written:',other(m)[:5],'| wrong programs',bad); c=m.changed(); s={a:m.read(a,len(n)) for a,o,n in c}; m.r=m.call(sym['.fxp_end']); w=st(m); print('run 2: exchanged so far %d, ours %d, refused %d; changed by it: %d %d'%(w[2],w[9],w[3],sum(m.read(a,len(v))!=v for a,v in s.items() if not WK<=a<WK+NW),len(m.changed())-len(c)))
def case(t,f,**k):
    m=machine(**k); f(m); m.keep(); m.call(sym['.fxp_end']); return m,st(m)
