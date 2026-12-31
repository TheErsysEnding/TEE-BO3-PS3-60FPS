"""t_loop.py [r20|fire] [seeds]: the job of step 36 with random marks per surface (byte +15, as the SPE job writes them) and random surfaces in the depth range of the weapon (bit 16 of the key):
same triangles in the same order, same registers except the three of texture unit 1, same numbers except z, w of constant 0, and these are exactly what the marks, the range and the material say; no record more than needed"""
import sys, random; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *; from t_stream import cmds
sn=(A or ['fire'])[0]; seeds=int(A[1]) if len(A)>1 else 6; S=Snap(sn); u=S.u32; fd,vp=view(u); T=u(vp+1904); LA,LN=u(T+48*19,),u(T+48*19+4); KEYS=[int.from_bytes(S.rd(LA+8*i,8),'big') for i in range(LN)]; Z=0x40100000; ONE=0x3f800000
def recs(b):
    o=0; R=[]
    while o<len(b) and b[o]!=0xc9:
        assert b[o]==0xca; full,cnt=b[o+7],b[o+6]; mk=int.from_bytes(b[o+16:o+32],'big'); tp=struct.unpack_from('>I',b,o+8)[0]; pl=struct.unpack_from('>I',b,o+12)[0]; q=o+32; c={}
        for k in range(128):
            if mk>>(127-k)&1: c[k]=b[q:q+16]; q+=16
        R.append((full,tp,pl,c)); o=q
    return R
def play(X,R):
    """every triangle: (address of its first index, registers, vertex constants, template, pixel constants)"""
    G={}; V={}; o=0; k=-1; cur={}; O=[]; tp=None; nd=0; ver=0; snap=None
    for h,v in X:
        me=h&0xfffc
        if h&3 or h&0xe0000003==0x20000000: pass
        elif me==0x1808:
            if v[0]:
                nd+=1
                while k+1<len(R) and R[k+1][2]-Z<=o: k+=1; cur=dict(R[k][3]) if R[k][0] else {**cur,**R[k][3]}; tp=R[k][1]
                snap=(tuple(sorted((a,b) for a,b in G.items() if a not in (0x1a20,0x1a24,0x1a30,0x1a28,0x1a2c,0x1a34,0x1a38,0x1844,0x181c,0x1820,0x1714,0x1824))),tuple(sorted(V.items())),tuple(G.get(a) for a in (0x1a20,0x1a24,0x1a28,0x1a2c,0x1a30,0x1a34,0x1a38,0x1844)),tp,cur)
        elif me==0x1824:
            for x in v:
                a=(x&0xffffff)*2+(G[0x181c]&~0); n=(x>>24)+1; assert G.get('part',0)==0 or 1; O.append((a,n,snap))
        elif me==0x1efc:
            for j in range(0,len(v)-1,4): V[v[0]+j//4]=v[1+j:5+j]
        elif h&0x40000000:
            for q in v: G[me]=q
        else:
            for j,q in enumerate(v): G[me+4*j]=q
        o+=4+4*len(v)
    # pieces of 256 indices -> triangles
    t=[]; i=0
    while i<len(O):
        a,n,s=O[i]; i+=1
        while n%3 or (i<len(O) and O[i][2] is s and O[i][0]==a+2*n): a2,n2,s2=O[i]; assert s2 is s and a2==a+2*n; n+=n2; i+=1
        t+=[(a+6*j,s) for j in range(n//3)]
    return t,nd
def machine2(new,sw=0):
    m=machine(sn,False); r=m.call(sym['.ndz_end'] if new else sym['.ndz_test'],*(() if new else (0,)))            # both: programs and marks of the materials; the old one goes back to the copy below
    if new: hooks(m); m.w32(WK,sw)
    else: m.call(sym['.ndz_test'],1)
    c=m.r32(m.r32(0xa79bd4)+160); m.map(Z,0x300000); m.w32(c+8,Z); m.w32(c+4,Z+0x180000); m.w32(c+36,Z+0x200000); m.w32(c+40,Z+0x2f0000); m.hook(0xa3b684,ret=0,log=False); m.w32(m.r32(vp+1908)+3960,m.r32(vp+1916)>>24<<24|0xa00061); m.keep(); return m,c
def run(m,c,ch):
    m.reset(); [m.write(a,b) for a,b in ch]; r=m.call(0x3cde2c,vp,c); assert r.stop=='ret' and not r.abi,(r,r.abi); a,b=m.r32(c+8),m.r32(c+36); R=recs(m.read(Z+0x200000,b-Z-0x200000)); t,nd=play(cmds(m.read(Z,a-Z)),R); return t,nd,len(R),r.n
if __name__=='__main__':
    mo,co=machine2(0); mn,cn=machine2(1); FE=fd+0x40000; bad=0; own={mn.r32(ITEMS+16*k+4) for k in range(8)}
    ent={k&0xffff:struct.unpack('>IIHH',S.rd(FE+16*(k&0xffff),12)) for k in KEYS}; mat=lambda k:u(0x1975580+4*(k>>32&0xfff))
    def cst(m,g):
        s=m.r32(g+32)
        for i in range(m.r32(g+20)>>4&63):
            if m.r32(s+32*i)==0x5daffd11: return m.r32(s+32*i+16,4)
    CM={mat(k):cst(mn,mat(k)) for k in KEYS}
    for seed in range(seeds):
        rnd=random.Random(seed); p=(0,0,.15,.5,1,.3)[seed%6]; MK={}; ch=[]; RG=[]
        for i,k in enumerate(KEYS):
            M=0 if seed%6==0 else rnd.choice((0,0,2,0x10,0x10,0x12,0x14,0x16,0x20,0x30,0x30,0x32)); MK[k&0xffff]=M; ch.append((FE+16*(k&0xffff)+15,bytes([M])))
            rg=rnd.random()<p; RG.append(rg); ch.append((LA+8*i,(k|(rg<<16)).to_bytes(8,'big')))
        to,do,ro,no=run(mo,co,ch); tn,dn,rn,nn=run(mn,cn,ch)
        ok=len(to)==len(tn) and all(a[0]==b[0] and a[1][:2]==b[1][:2] and {k:v for k,v in a[1][4].items() if k}=={k:v for k,v in b[1][4].items() if k} for a,b in zip(to,tn))
        # what every surface needs
        base=min(a for a,_ in to)-min(ent[k&0xffff][1] for k in KEYS if (k>>52&15)==9)*2 if 0 else None; j=0; w=0; C=collections.Counter(); order=[(k,rg) for k,rg in zip(KEYS,RG) if k>>52&15==9]; W0=set()
        # triangles in the stream belong to the surfaces in their order; clouds (type b) are skipped by their template
        for k,rg in order:
            n=ent[k&0xffff][0]; g=mat(k); cs=CM[g]
            while tn[j][1][3] not in own: j+=1
            for q in range(n):
                s=tn[j][1]; assert s[3] in own; x=struct.unpack('>4I',s[4][0]); M=MK[k&0xffff]; z=ONE if (M&0x16)==0x10 and cs[3]==ONE else cs[2]; ww=cs[3]
                if ww==ONE: ww=(ONE if rg else 0x40000000)|(0x80000000 if M&0x20 else 0)
                w+=x!=(cs[0],cs[1],z,ww); W0.add(s[2]); C[(z!=0,struct.unpack('>f',struct.pack('>I',ww))[0])]+=1; j+=1
        while j<len(tn): assert tn[j][1][3] not in own; j+=1
        print('seed %d: triangles %d, draws %d -> %d, records %d -> %d, instructions %+d | order, registers, other numbers: %s | wrong marks %d | unit 1 %s | (one picture, w): %s'%(seed,len(to),do,dn,ro,rn,nn-no,'the same' if ok else 'DIFFERENT',w,[['%x'%y for y in x] for x in W0],dict(C))); bad+=(not ok)+w
    # switched off: exactly the numbers of the material
    for sw in (8,1):
        mn.reset(); mn.w32(WK,sw); mn.keep(); t,d,r,n=run(mn,cn,ch); print('switch word',sw,'draws',d,'records',r,'numbers of the material everywhere:',all(struct.unpack('>4I',s[4][0]) in set(CM.values()) for a,s in t if s[3] in own))
    print('WRONG:',bad)
