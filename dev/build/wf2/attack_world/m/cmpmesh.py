"""cmpmesh.py ref.bin new.bin list [-v]: compares the list of the sun maps without and with the common draw (files of sim2).
(1) all draws that the new list still writes itself: same state (all registers, constants, own program slots), same indices as in the old list or a shortened list, in the same order (as cmpcut.py)
(2) the common draw: called exactly once per piece; its state = state of the old draws it stands for, except the registers of the corners; program = the last four instructions; every triangle has, bit for bit, the three world corners that the
    chip calculates for a triangle of an old draw that is missing (each old triangle at most once), and every old triangle that is nowhere is useless: turned away or without a texel centre (also with corners moved by 0.004 texels)"""
import sys; ARG=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/attack_world/m'); import cmpcut as K, collections; from cmpcut import *
UN={0x181c,0x1714,0x1808,0x100}
NOUSE=set(range(0x1684,0x16c0,4))|set(range(0x1744,0x1780,4))|set(range(0x1a00,0x1c00))|{0x900,0x904,0x908,0x90c,0x910,0x914,0x918,0x91c,0x1ff8,0xb40,0x1840}      # corners 1..15, textures, picture units of the vertex programs: the plain caster (program with only the position, pixel program of one instruction without a texture) uses none of them
def run2(f,t):
    """-> memory, own draws (tuples as in cmpcut.run), draws of the common piece (state, [(first, n)...]), program slots at the end, end"""
    m=Mem(f); start=V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t+8); start+=0x200000 if (start+0x200000&~15) in m.P else 0; G={}; C={}; T=[]; D=[]; Z=[]; nw=0; end=None; prim=0; seen=0; slot=0; P={}; calls=0
    for a,me,V in walk(m,start):
        if isinstance(me,str): end=(hex(a),me); break
        if a==start:
            seen+=1
            if seen>1: end=(hex(a),'START AGAIN'); break
        if me==0x20001:
            calls+=1; q=0x30000000+(V[0]&0x0fffffff)
            if struct.unpack('>4I',m.rd(q,16))[1:3]!=(0x41e9c,508): G[-1]=V[0]                 # (the common piece is no vertex program)
            continue
        ni=me>>16; me&=0xffff; nw+=1+len(V)
        if me==0x1efc:
            for i,v in enumerate(V[1:]): C[4*V[0]+i]=v
            continue
        if me==0x1e9c:
            slot=4*V[0]
            if len(V)>1: G[0x1ea0]=V[1]
            continue
        if 0xb80<=me<0xc00:
            for v in V: P[slot]=v; slot+=1
            continue
        for i,v in enumerate(V):
            r=me+(0 if ni else 4*i)
            if r==0x1824: T.append((v&0xffffff,(v>>24)+1)); continue
            if r==0x1808:
                if v: T=[]; prim=v
                elif T:
                    if G.get(0x1ea0,0): Z.append((dict(G),dict(C),T,[P.get(4*G[0x1ea0]+i) for i in range(16)],prim,len(D),[P.get(i) for i in range(36)]))
                    else:
                        b=G.get(0x181c,0); x0,n=b+2*T[0][0],sum(q[1] for q in T); assert all(T[k][0]+T[k][1]==T[k+1][0] for k in range(len(T)-1)),'batches do not follow each other'
                        S=tuple(sorted((k,x) for k,x in G.items() if k not in UN)); h=hashlib.md5(repr((prim,S,sorted(C.items()),sorted((k,v) for k,v in P.items() if k<4*508))).encode()).hexdigest()
                        I=np.frombuffer(m.rd(0x30000000+(x0&0x7fffffff),2*n),'>u2').astype(np.int64) if G.get(0x1820,0)&15==1 else None
                        D.append((h,x0,n,I,G.get(0x1680,0),{k:C[k] for k in list(range(4*372,4*380))+list(range(4*392,4*393)) if k in C},G.get(0x183c,0),(G.get(0xa30),G.get(0xa34),G.get(0xa20),G.get(0xa24)),G.get(0x173c,0),G.get(-1,0),prim,G.get(0x1830),G.get(0x1834),S,G.get(0x1740)))
                    T=[]
                continue
            G[r]=v
    return m,D,Z,nw,end,calls
def mul(a,b): return (a.astype(np.float64)*np.asarray(b,np.float64)).astype(F)
def add1(a,b):
    """sum of the chip's vertex unit (../round.py): the smaller number is cut half a step below the last place of the larger one, the result is cut off"""
    a,b=np.broadcast_arrays(np.asarray(a,np.float64),np.asarray(b,np.float64)); s=np.abs(a)>=np.abs(b); x=np.where(s,a,b); y=np.where(s,b,a); u=np.ldexp(1.,np.frexp(x)[1]-25); r=x+np.trunc(y/u)*u; f=r.astype(F); g=np.abs(f.astype(np.float64))>np.abs(r); f[g]=np.nextafter(f[g],F(0)); return f+F(0)
def world(d,I,rnd='N1'):
    """finished corners (raw 32 bit words) of the indices I, calculated like the chip: product to the nearest 32 bit number, sum as in add1 (rnd NN: sum to the nearest)"""
    P=np.frombuffer(V_.rd(0x30000000+(d[4]&0x7fffffff)+8*(int(I.min())+d[8]),8*int(I.max()-I.min()+1)),'>i2').reshape(-1,4)[I-I.min()].astype(F); C=d[5]; c=lambda k: np.array([ff(C[4*k+i]) for i in range(4)],F); A=add1 if rnd=='N1' else lambda a,b: np.asarray(a,F)+np.asarray(b,F)
    p=A(mul(P[:,:3],c(392)[3]),c(392)[:3]); W=mul(p[:,1:2],c(377)[:3]); W=A(mul(p[:,0:1],c(376)[:3]),W); W=A(mul(p[:,2:3],c(378)[:3]),W); W=A(c(379)[:3],W); assert W.dtype==np.float32
    return np.frombuffer(W.astype('>f4').tobytes(),'>u4').reshape(-1,3).astype(np.uint64)
MIX=[np.uint64(x) for x in (0x9E3779B97F4A7C15,0xC2B2AE3D27D4EB4F,0x165667B19E3779F9,0x27D4EB2F165667C5,0x85EBCA77C2B2AE63,0xFF51AFD7ED558CCD,0xC4CEB9FE1A85EC53,0x2545F4914F6CDD1D,0xD6E8FEB86659FD93)]
def tkey(W):
    """one 64 bit number per triangle (n x 9 raw words)"""
    h=np.zeros(len(W),np.uint64)
    with np.errstate(over='ignore'):
        for i in range(9): h=(h^(W[:,i]+MIX[i]))*MIX[(i+3)%9]; h^=h>>np.uint64(29)
    return h
def compare(fa,fb,t,verbose=False):
    ma,a,za,wa,ea,ca=run2(fa,t); mb,b,zb,wb,eb,cb=run2(fb,t); assert not za; j=0; miss=[]; tri=[0,0]; ok=True; same=short=0; standin=[]
    for i,d in enumerate(a):
        n=d[2]//3; tri[0]+=n
        if j<len(b) and b[j][0]==d[0]:
            e=b[j]
            if e[1]==d[1] and e[2]==d[2]: j+=1; tri[1]+=n; same+=1; continue
            To,Tn=d[3].reshape(-1,3),e[3].reshape(-1,3); k=0; lost=[]; ko=To[:,0]<<32|To[:,1]<<16|To[:,2]; kn=Tn[:,0]<<32|Tn[:,1]<<16|Tn[:,2]
            for q,x in enumerate(ko):
                if k<len(kn) and kn[k]==x: k+=1
                else: lost.append(q)
            if k==len(kn) and len(kn)<len(ko): j+=1; tri[1]+=len(kn); short+=1; miss.append((d,To[lost],0)); continue
        miss.append((d,d[3].reshape(-1,3),1)); standin.append(i)
    if j!=len(b): print('NOT EQUAL: draw %d of %d of the new list fits nothing'%(j,len(b))); ok=False
    # the common draw
    WT=[]; ndr=0; words=0; nz=0
    for G,C,T,P,prim,pos,P0 in zb:
        nz+=1; ndr+=len(T); I=[]; base=G[0x181c]
        for f,n in T: I.append(np.frombuffer(mb.rd(0x30000000+(base&0x7fffffff)+2*f,2*n),'>u2'))
        I=np.concatenate(I).astype(np.int64); assert len(I)%3==0 and prim==5 and G[0x1740]==0x10c32 and G.get(0x173c,0)==0; vb=0x30000000+(G[0x1680]&0x7fffffff); lo,hi=int(I.min()),int(I.max()); W=np.frombuffer(mb.rd(vb+12*lo,12*(hi-lo+1)),'>u4').reshape(-1,3)
        WT.append(W[I-lo].reshape(-1,9).astype(np.uint64)); tri[1]+=len(I)//3
        E=['00009c6c 0097502a 8106c0c3 6041fffc','00009c6c 01174000 0106c0c3 60a1fffc','00009c6c 01176055 0106c0c3 60a1fffc','401f9c6c 0117707f 8106c0c3 60a1ff81']
        if ['%08x'%x for x in P]!=' '.join(E).split(): print('WRONG PROGRAM'); ok=False
    new=np.concatenate(WT) if WT else np.zeros((0,9),np.uint64); cnt=collections.Counter(tkey(new).tolist()); used=0; useless=[0,0]; bad=0; stdiff=collections.Counter(); stand=0
    gz=dict((k,v) for k,v in zb[0][0].items()) if zb else {}
    for d,T,whole in miss:
        left=np.ones(len(T),bool)
        if whole and d[14]==0x10845 and zb:
            W=world(d,T.reshape(-1)).reshape(-1,9); hit=[]
            for q,x in enumerate(tkey(W).tolist()):
                if cnt.get(x,0)>0: cnt[x]-=1; left[q]=False; used+=1
            if not left.all():
                stand+=1; G=dict(d[13])
                for r in set(G)|set(gz):
                    if r in UN or r in (0x1680,0x1740,0x1ea0,-1): continue
                    if G.get(r)!=gz.get(r): stdiff[r]+=1
                for k in range(4*372,4*376):
                    if d[5].get(k)!=zb[0][1].get(k): stdiff['c%d'%k]+=1
        T=T[left]
        if not len(T): continue
        u,inv=np.unique(T,return_inverse=True); X,Y,H=corners(d,u); out=np.zeros(len(T),np.int64); lamp=not np.allclose(H[:,3],1); HH=H[:,[0,1,3]].astype(np.float64)
        for m in (0.,.004):
            if lamp: checkp(HH,inv.reshape(-1,3).astype(np.int64),1 if d[6] else 0,m,float(ff(d[7][0])),out)
            else: check(X,Y,inv.reshape(-1,3).astype(np.int64),1 if d[6] else 0,m,out)
            bad+=int((out==0).sum())
            if m: useless[0]+=int((out==1).sum()); useless[1]+=int((out==2).sum())
    rest=sum(v for v in cnt.values() if v>0); hard={r:n for r,n in stdiff.items() if r not in NOUSE}
    if rest or bad or hard: ok=False
    if ea[1]!=eb[1]: ok=False
    print('list %d: %s | draws %d -> %d own (%d the same, %d short) + %d groups with %d pieces that stand for %d draws; triangles %d -> %d; words %d -> %d, calls %d -> %d; finished triangles %d, found bit for bit %d, WITHOUT AN ORIGINAL %d; missing ones turned away %d, no centre %d, VIOLATIONS %d; other registers that differ: %s ; unused ones: %s; end %s %s'%(t,'RIGHT' if ok else 'WRONG',len(a),len(b),same,short,nz,ndr,stand,tri[0],tri[1],wa,wb,ca,cb,len(new),used,rest,*useless,bad,' '.join('%s:%d'%((('%x'%k) if isinstance(k,int) else k),v) for k,v in hard.items()) or 'none',' '.join('%x:%d'%(k,v) for k,v in sorted(stdiff.items(),key=str) if k in NOUSE)[:160],ea,eb))
    if verbose:
        c=collections.Counter()
        for d in b:
            if d[2]>=64: c[('%x'%d[9],'%x'%(d[14] or 0),'cull %x'%(d[6] or 0))]+=1
        print('   big draws that are still written:',c.most_common(12))
    return ok
if __name__=='__main__': sys.exit(0 if compare(ARG[0],ARG[1],int(ARG[2]),'-v' in ARG) else 1)
