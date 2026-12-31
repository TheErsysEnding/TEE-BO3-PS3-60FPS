"""t_stream.py [r20|fire]: the whole job of step 36 (3cde2c, list 19) and the list of step 31 (3f3ec8: 14, 15, 16) of the snapshot in the interpreter, game against changed: commands for the chip and records for the shortener"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *
def cmds(b):
    i=0; L=[]; w=struct.unpack('>%dI'%(len(b)//4),b)
    while i<len(w):
        h=w[i]
        if h&0xe0000003==0x20000000 or h&3: L.append((h,())); i+=1; continue
        k=h>>18&2047; L.append((h,w[i+1:i+1+k])); i+=1+k
    return L
def go(sn,new,fn=0x3cde2c,args=()):
    m=machine(sn,True); u=m.r32; fd,vp=view(u)
    if new: hooks(m); r=m.call(sym['.ndz_end']); assert not r.abi
    Z=0x40100000; m.map(Z,0x300000); ctx=u(0xa79bd4); c=u(ctx+160); print('context %x:'%c,['%x'%x for x in u(c,16)]); m.w32(c+8,Z); m.w32(c+4,Z+0x180000); m.w32(c+36,Z+0x200000); m.w32(c+40,Z+0x2f0000)
    R=ppcrun.Regs(); 
    if new:
        r=m.call(sym['.ndz_key'],regs={'r26':vp}) if 0 else None; m.w32(u(vp+1908)+3960,u(vp+1916)>>24<<24|0xa00061)
    Q=[]
    def push(x): Q.append((x.regs.r[3]&0xffffffff,x.read(x.regs.r[4]&0xffffffff,128),[hex(v&0xffffffff) for v in x.regs.r[5:9]])); return 0
    m.hook(0xa3b684,py=push,log=False); m.keep(); r=m.call(fn,vp,c,*args); print('new' if new else 'old',r,r.abi); a,b=u(c+8),u(c+36); print('commands %x records %x'%(a-Z,b-Z-0x200000),'jobs',len(Q),[(hex(a),b[:64].hex(' ',4),x) for a,b,x in Q][:3]); return m,m.read(Z,a-Z) if a>Z else b'',m.read(Z+0x200000,b-Z-0x200000) if b>Z+0x200000 else b''
if __name__=='__main__':
    sn=(A or ['fire'])[0]; mo,co,ro=go(sn,0)
    def recs(b):
        """records for the shortener (d2 / ca): list of (address, full, template, length word, constants after this record)"""
        o=0; R=[]; cur={}
        while o<len(b):
            if b[o]==0xc9: break
            assert b[o]==0xca,(hex(o),b[o:o+16].hex()); full,cnt=b[o+7],b[o+6]; tp=struct.unpack_from('>I',b,o+8)[0]; mk=int.from_bytes(b[o+16:o+32],'big'); h=b[o:o+16]; q=o+32
            if full: cur={}
            for k in range(128):
                if mk>>(127-k)&1: cur[k]=b[q:q+16]; q+=16
            R.append((o,full,tp,h.hex(),dict(cur))); o=q
        return R
    mn,cn,rn=go(sn,1); A,B=cmds(co),cmds(cn); RA,RB=recs(ro),recs(rn); print('commands',len(A),len(B),'records',len(RA),len(RB))
    print('first record',RA[0][3],'|',RB[0][3])
    def play(X):
        """at every BEGIN: registers, vertex constants, draw commands"""
        R={}; D=[]; i=0; Q=[]
        while i<len(X):
            h,v=X[i]; me=h&0x3fffc
            if h&3 or h&0xe0000003==0x20000000: R['jump']=R.get('jump',0)+1; i+=1; continue
            if me&0xffff==0x1808 and v:
                if v[0]: P=[]; D.append([dict(R),P])
                i+=1; continue
            if me&0xffff in (0x1824,0x1814,0x1810): D[-1][1].append((h,v)); i+=1; continue
            if me&0xffff==0x1efc: 
                for k in range(0,len(v)-1,4): R[('c',v[0]+k//4)]=v[1+k:5+k]
            elif h&0x40000000: 
                for q in v: R[me&0xffff]=q
            else:
                for k,q in enumerate(v): R[(me&0xffff)+4*k]=q
            i+=1
        return D,R
    DA,EA=play(A); DB,EB=play(B); print('draws',len(DA),len(DB))
    f=lambda x:'-' if x is None else '%x'%x if isinstance(x,int) else str(x)
    def diff(a,b): return {k:(a.get(k),b.get(k)) for k in set(a)|set(b) if a.get(k)!=b.get(k)}
    T=collections.Counter(); same=0
    if len(DA)==len(DB):
        for (ra,qa),(rb,qb) in zip(DA,DB):
            d=diff(ra,rb); same+=qa==qb; T[tuple(sorted(('%x'%k if isinstance(k,int) else str(k),f(x),f(y)) for k,(x,y) in d.items()))]+=1
        print('draw commands the same:',same,'of',len(DA)); [print('  ',n,'draws differ in',t) for t,n in T.most_common()]; print('behind the last draw:',[('%x'%k if isinstance(k,int) else str(k),f(x),f(y)) for k,(x,y) in diff(EA,EB).items()])
    # records: programs and constants in force at every draw (the record names the place in the command list from which on it is valid)
    TA=collections.Counter(r[2] for r in RA); TB=collections.Counter(r[2] for r in RB); own={mn.r32(ITEMS+16*k+4):ROLE[k] for k in range(8)}; S=Snap(sn); tn={S.u32(x+4):S.cs(S.u32(x),60).split('#')[1][:8] for x in Pools(S).items(7) if S.cs(S.u32(x),60).startswith('effect_simple')}
    print('records old',{tn.get(a,'%x'%a):n for a,n in TA.items()}); print('records new',{('own '+own[a]) if a in own else tn.get(a,'%x'%a):n for a,n in TB.items()})
    def force(X,R):
        """(template, constants) at every BEGIN"""
        o=0; k=-1; cur={}; O=[]
        for h,v in X:
            if h&0x3fffc==0x41808&0x3fffc and v and v[0]:
                while k+1<len(R) and int(R[k+1][3][24:],16)-0x40100000<=o:
                    k+=1; cur=dict(R[k][4]) if R[k][1] else {**cur,**R[k][4]}
                O.append((R[k][2],dict(cur)))
            o+=4+4*len(v)
        return O
    FA,FB=force(A,RA),force(B,RB); n=ok=0; W=collections.Counter()
    for (ta,ka),(tb,kb) in zip(FA,FB):
        d=[k for k in set(ka)|set(kb) if ka.get(k)!=kb.get(k)]; n+=1; ok+=(own.get(tb)==tn.get(ta) if tb in own else ta==tb) and (not d or d==[0] and ka[0][:8]==kb[0][:8])
        if 0 in kb and tb in own: W[struct.unpack('>4f',ka[0])[2:]+('->',)+struct.unpack('>4f',kb[0])[2:]]+=1
    print('draws: the same program (our form) and the same numbers except z, w of constant 0:',ok,'of',n); print('  z, w:',dict(W))
