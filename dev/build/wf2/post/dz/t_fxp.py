"""t_fxp.py [r20c|fire|r20] [cost]: runs the corrected part (its machine code, in the PPE interpreter) over a snapshot as if the files had just been loaded.
Checks (environment FXG = generator, fx3gen or fx4gen): the 8 effect programs are exactly those of the generator (unpacked again), heads, tables and lengths right; the marks are those of an own evaluation in Python; a second run changes nothing; wrong bytes in an old program -> it stays; nothing else is written; the table of the shortener;
no shortener -> nothing exchanged; a foreign program, a decal, a tracer, a laser, a beam, a film, a shared constant block, another blend state -> the mark goes away"""
import sys; sys.dont_write_bytecode=True; A=sys.argv[1:]; sys.argv=['x']; sn=next((a for a in A if a in ('r20c','fire','r20')),'r20c')
import os; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/build/wf2/fpload']
from lib import *; import time, ppcrun, partlive as pl; G=__import__(os.environ.get('FXG','fx3gen')); from fxlib import load, assets, Tpl; from snapmem import Snap; sys.path.insert(0,'@BO3@/build/wf2/fx'); from fxbet import regs
pl.O=HERE+'x/'; AT,WK=0xd3c000,0x2c9e000; NW=48
b,sym=pl.build('fxp',['build/wf2/post/dz/c/fxp.c','build/wf2/post/dz/c/%s_data.S'%('fxp4' if G.__name__=='fx4gen' else 'fxp'),'build/wf2/post/dz/c/hooks.S'],{'FXPW':WK},AT); print(len(b),'bytes of code and data')
S=Snap(sn); S2=Snap('r20'); L=[x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')]; old={}
for x in L: x['t']=load(S,x); old[x['pool']]=(S.rd(x['pool'],16),S.rd(x['data'],x['total']))
u=S.u32; P=lambda t:[int(v) for v in S.words(0x14f2780+24*t,6)]; f4=lambda *v:struct.pack('>%df'%len(v),*v)
STUB=0xbe8680+0x5900
def machine(short=True):
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); m.write(AT,b); m.write(WK,bytes(NW))
    if short: m.write(STUB,S2.rd(STUB,0x90)); m.write(0xdc8400,S2.rd(0xdc8400,32))         # r20c is the clean game: put the stub and the head of the shortener of version 19 in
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
            for m in M: use[m].append(q[0xc8]>6 or bool((q[0xc0] or q[0xc1]) and (q[0xbc]&32 or q[0xbc]&16 and (q[0xbe] or q[0xbc]&4))))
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
x=next(x for x in L if '#84eaf22a' in x['name']); m,w=case('',lambda m:m.write(x['data']+100,bytes([m.read(x['data']+100,1)[0]^1]))); print('one bit of 84eaf22a wrong: exchanged',w[2],'refused',w[3],'the entry stays' if m.read(x['pool'],16)==old[x['pool']][0] else 'ENTRY CHANGED')
m,w=case('',lambda m:m.w32(WK,1)); print('switched off: changes outside the counters',len([1 for a,o,n in m.changed() if not WK<=a<WK+NW]))
m,w=case('',lambda m:m.write(0xdc8404,bytes(4))); print('shortener off: exchanged',w[2],'table',w[10]); m,w=case('',lambda m:m.write(STUB,bytes(0x90))); print('no shortener: exchanged',w[2],'table',w[10])
m,w=case('',lambda m:m.write(0xdc8410,bytes(4))); print('shortener without a table: exchanged',w[2],'table',w[10])
# deliberately changed surroundings: a mark that was 1 has to go
good=[a for a,v in M.items() if v[1]==v[2]==v[3]==1]; v0=good[0]; v1=good[-1]; mk=lambda m,a:struct.unpack('>4f',m.read(a,16)); w32=lambda *v:struct.pack('>%dI'%len(v),*v)
def el(kind=None):                                                             # first element of an effect that uses the material of v0
    e=P(39); f=free(e)
    for i in range(e[2]):
        a=e[0]+0x50*i
        if a in f or not u(a+0x1c): continue
        for k in range(sum(struct.unpack('>4H',S.rd(a+8,8)))):
            q=u(a+0x1c)+0x21c*k
            if S.rd(q+0xc9,1)[0]==1 and u(q+0xe0)==MA[v0] and S.rd(q+0xc8,1)[0]<7: return q
E=el(); print('test material',S.cs(u(MA[v0]),60),'element %x'%E)
def blend(m): m.write(E+0xbc,bytes([0x90])); m.write(E+0xbe,b'\x1e'); m.write(E+0xc0,b'\x02\x02')
def decal(m): r=0x2c9e800; m.write(r,w32(0,MA[v0],0,0)); m.write(E+0xc8,b'\x0d'); m.write(E+0xe0,w32(r))
def item(t,o):
    def f(m):
        e=P(t); fr=free(e); a=next(e[0]+e[1]*i for i in range(e[2]) if e[0]+e[1]*i not in fr); m.write(a+o,w32(MA[v0]))
    return f
def fitem(t,o):
    def f(m): e=P(t); a=next(e[0]+e[1]*i for i in range(e[2]) if e[0]+e[1]*i in free(e)); m.write(a+o,w32(MA[v0]))
    return f
def shared(m): m.write(MA[v0]+32,w32(u(MA[v1]+32))); blend(m)
def foreign(m):
    ts=u(MA[v0]+24); t=next(u(ts+12+4*i) for i in range(37) if u(ts+12+4*i)); g=P(7); n=next(g[0]+16*i for i in range(g[2]) if g[0]+16*i not in free(g) and not S.cs(u(g[0]+16*i),40).startswith('effect')); m.write(t+8+8,w32(n))
def state(v):
    def f(m): m.write(u(MA[v0]+36),w32(v))
    return f
def mask(m):
    a=u(MA[v0]+28)
    while u(a)!=0x34614347: a+=24
    e=next(q for q in range(0x1650000,0x165a000,8) if 0) if 0 else None; r=0x2c9e900; m.write(r,w32(r+16)); m.write(r+16,b'$white_reveal2\0'); m.write(a+12,w32(r))
for t,f,want in (('unchanged',lambda m:0,(0,1,1,1)),('element blends',blend,(0,1,0,1)),('decal',decal,(0,1,0,1)),('film',item(28,0x40),(0,1,0,1)),('tracer',item(60,8),(0,1,0,1)),('laser',item(102,4),(0,1,0,1)),('beam',item(103,4),(0,1,0,1)),('foreign program in the technique',foreign,(0,0,0,0)),('state ONE ONE',state(0x19220922),(0,1,1,0)),('state alpha part ONE',state(0x19220965),(0,1,1,0)),('state ONE, 1 - alpha',state(0x19620962),(0,1,1,0)),('state 125',state(0x19250925),(0,1,1,1)),('other mask',mask,(0,0,1,1))):
    m,w=case(t,f); g=mk(m,v0); print('  %-36s marks %s %s'%(t,g,'right' if g==want else 'WRONG, expected %s'%(want,)),'' if t!='foreign program in the technique' else 'materials with a foreign program: %d'%w[11])
m,w=case('shared',shared); a=u(MA[v1]+32); g=mk(m,v1); print('  %-36s marks %s %s'%('shared constants, first one blends',g,'right' if g[2]==0 else 'WRONG'))
def rev(m): shared(m); 
m=machine(); m.w32(WK,2); m.keep(); m.call(sym['.fxp_end']); w=st(m); print('switch 2: marks y z w',w[4],w[5],w[8]); m=machine(); m.w32(WK,4); m.keep(); m.call(sym['.fxp_end']); w=st(m); print('switch 4: marks y z w',w[4],w[5],w[8])
if 'cost' in A: m=machine(); m.option('mode',2); r=m.call(sym['.fxp_end']); print('cost %.0f cycles = %.2f ms'%(r.cyc,r.cyc/3.2e6))
