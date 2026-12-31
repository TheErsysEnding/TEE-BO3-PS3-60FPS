"""t_fxp.py [r20c|fire]: runs the part fxp (its machine code, in the PPE interpreter) over a snapshot as if the map had just been loaded.
Checks: the 8 effect programs are exactly our templates (unpacked again), heads, tables and lengths right; the marks are those of the own evaluation in Python (fxlive.py make); a second run changes nothing; wrong bytes in an old program -> it stays; nothing else is written"""
import sys,struct,time,os,pickle,collections; A=sys.argv[1:]; sys.argv=['x']; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/fpload','@BO3@/build/wf2/fx']
sn=A[0] if A else 'r20c'; import ppcrun; from dump import *; import partlive as pl, fxgen, fxbet; pl.O='@BO3@/build/wf2/fx/x/'; AT,WK=0xd3c000,0x2c98c00
b,sym=pl.build('fxp',['build/wf2/fx/c/fxp.c','build/wf2/fx/c/fxp_data.S'],{'FXPW':WK},AT); print(len(b),'bytes of code and data')
S=Snap(sn); L=[x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')]; old={}
for x in L: x['t']=load(S,x); old[x['pool']]=(S.rd(x['pool'],16),S.rd(x['data'],x['total']))
def machine(): m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); m.write(AT,b); m.write(WK,bytes(32)); m.keep(); return m
def marks():
    """own evaluation with the snapshot: {address of the constant: (y, z)}"""
    u=S.u32; P=lambda t:[int(v) for v in S.words(0x14f2780+24*t,6)]; O={}
    def free(e):
        f=set(); q=e[5]
        while q: f.add(q); q=u(q)
        return f
    e=P(39); f=free(e); use=collections.defaultdict(list)
    for i in range(e[2]):
        a=e[0]+0x50*i
        if a in f: continue
        el=u(a+0x1c); n=sum(struct.unpack('>4H',S.rd(a+8,8)))
        for k in range(n if el else 0):
            q=S.rd(el+0x21c*k,0x21c); v,=struct.unpack_from('>I',q,0xe0); M=[v] if q[0xc9]==1 else [u(v+64*j) for j in range(q[0xc9])] if v else []
            for m in M: use[m].append(bool(q[0xbc]&16 and (q[0xbe] or q[0xbc]&4) and (q[0xc0] or q[0xc1])))
    e=P(6); f=free(e)
    for i in range(e[2]):
        a=e[0]+0x28*i
        if a in f: continue
        w=[int(v) for v in S.words(a,10)]; n=w[5]>>4&63
        if not w[8]: continue
        for k in range(n):
            if u(w[8]+32*k)==0x5daffd11:
                im=[struct.unpack('>6I',S.rd(w[7]+24*j,24)) for j in range((w[8]-w[7])//24)]; mk=[S.cs(u(q[3]),40) for q in im if q[0]==0x34614347]
                O[w[8]+32*k+16]=(1.0 if mk and all(q=='$white_reveal' for q in mk) else 0.0,1.0 if use.get(a) and not any(use[a]) else 0.0); break
    return O
m=machine(); t0=time.time(); r=m.call(sym['.fxp_end']); assert not r.abi,r.abi; w=m.r32(WK,8); print('run 1: %d instructions, counters %s, %.1f s'%(r.n,w,time.time()-t0)); bad=0; OK=[]
for x in L:
    k=next((k for k in fxgen.ROLE if x['name'].endswith(k)),None); e,d=old[x['pool']]; ne=m.read(x['pool'],16)
    if k is None: bad+=ne!=e or m.read(x['data'],len(d))!=d; continue
    ln=(struct.unpack('>4I',ne)[3]>>16)+17; nd=m.read(x['data'],ln); q=Tpl(nd+bytes(32),1); p,c=fxgen.asm(fxgen.text(k)); u=len(p)//16; z=bytearray(p)
    for P in c.values():
        for a in P: z[16*a:16*a+16]=bytes(16)
    same=q.prog==bytes(z) and [(a,P) for a,_,P in q.con]==[(a,c.get(a,[u])) for a,_,_ in x['t'].con] and q.regs==fxbet.regs(p) if hasattr(q,'regs') else q.prog==bytes(z) and [(a,P) for a,_,P in q.con]==[(a,c.get(a,[u])) for a,_,_ in x['t'].con] and q.head[2]==fxbet.regs(p)
    h0,h1=x['t'].head,q.head; hs=all(h0[i]==h1[i] for i in range(16) if i not in (2,6,7,14)) and struct.unpack_from('>H',h1,6)[0]==u and 16+(h1[14]+1)*16<ln; es=ne[:8]==e[:8] and ne[8:12]==e[8:12] and ne[14:]==e[14:]; tail=m.read(x['data']+ln,len(d)-ln)==d[ln:]
    print('  ',x['name'],'program right' if same else 'WRONG','head right' if hs else 'HEAD WRONG','entry right' if es else 'ENTRY WRONG','rest of the place untouched' if tail else 'REST CHANGED',len(d),'->',ln); bad+=not(same and hs and es and tail); OK.append((x['data'],len(d)))
M=marks(); bm=0
for a,(y,z) in M.items(): v=struct.unpack('>4f',m.read(a,16)); bm+=v!=(0.0,y,z,0.0)
print(len(M),'materials with the constant, white',sum(y for y,_ in M.values()),'one picture',sum(z for _,z in M.values()),'; marks different from the own evaluation:',bm)
if sn=='r20c':
    J={0:0}; Q=pickle.load(open('@BO3@/build/wf2/fx/x/live.pkl','rb')); print('fxlive.py: white',sum(q[3] for q in Q),'one picture',sum(q[4] for q in Q))
def other(m): return [(hex(a),len(n)) for a,o,n in m.changed() if not (any(s<=a and a+len(n)<=s+l for s,l in OK) or WK<=a<WK+32 or any(x['pool']+12<=a and a+len(n)<=x['pool']+16 for x in L) or any(k+4<=a and a+len(n)<=k+12 for k in M))]
print('other places written:',other(m)[:5],'wrong programs',bad); c=m.changed(); s={a:m.read(a,len(n)) for a,o,n in c}; r=m.call(sym['.fxp_end']); w=m.r32(WK,8); print('run 2:',w,'changed by it:',sum(m.read(a,len(v))!=v for a,v in s.items() if not WK<=a<WK+32),len(m.changed())-len(c))
m=machine(); x=next(x for x in L if x['name'].endswith('84eaf22a')); m.write(x['data']+100,bytes([m.read(x['data']+100,1)[0]^1])); m.keep(); m.call(sym['.fxp_end']); w=m.r32(WK,8); print('one bit of 84eaf22a wrong: exchanged',w[2],'refused',w[3],'the entry stays' if m.read(x['pool'],16)==old[x['pool']][0] else 'ENTRY CHANGED')
m=machine(); m.w32(WK,1); m.keep(); m.call(sym['.fxp_end']); print('switched off: changes outside the counters',len([1 for a,o,n in m.changed() if not WK<=a<WK+32]))
if 'cost' in A: m=machine(); m.option('mode',2); r=m.call(sym['.fxp_end']); print('cost %.0f cycles = %.2f ms'%(r.cyc,r.cyc/3.2e6))
