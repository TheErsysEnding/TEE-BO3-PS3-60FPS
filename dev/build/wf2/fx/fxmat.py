"""fxmat.py: all materials of the map that use effect_simple programs: textures (name, size), constants, number of pictures in the texture"""
import sys, struct, json, collections; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fpload']
from dump import *
S=Snap('r20c'); u=S.u32; PO={x['pool']:x for x in assets(S)}; n=0; C=collections.Counter(); T2=collections.Counter(); seen=0
def images(m,w):
    nt=((w[8] or w[9])-w[7])//24 if w[7] else 0; O=[]
    for k in range(min(nt,20)): O.append(S.rd(w[7]+24*k,24))
    return O
rows=[]
for m in range(0x137da40,0x13a5a40,0x28):
    w=[int(x) for x in S.words(m,10)]
    if not (0x30000000<=w[0]<0x3a000000 and 0x13bc0a0<=w[6]<0x13d1860): continue
    ts=w[6]; ent=S.rd(w[4],40); P={}
    for ty in range(37):
        t=u(ts+12+4*ty)
        if not t or ent[ty]==255: continue
        np_=u(t+4)&0xffff
        for p in range(min(np_,4)):
            f=u(t+8+36*p+8)
            if f in PO and 'effect_simple' in PO[f]['name']: P[ty]=(PO[f]['name'].split('#')[1],u(t+8+36*p+4))
    if P: rows.append((m,w,P))
print(len(rows),'materials with effect_simple')
if A and A[0]=='raw':
    for m,w,P in rows[:int(A[1])]:
        print('%x'%m,S.cs(w[0],80),' '.join('%08x'%x for x in w),P)
        print('   +4',S.rd(m+4,16).hex(' ',4)); 
        for i,b in enumerate(images(m,w)): print('   tex',i,b.hex(' ',4),[ (S.cs(int(x),70) if S.ok(int(x),70) else '') for x in struct.unpack('>6I',b)])
        nc=w[5]>>4&63
        for k in range(nc if w[8] else 0):
            d=S.rd(w[8]+32*k,32); print('   con',d[:4].hex(),d[4:16].split(b'\0')[0].decode('latin1'),struct.unpack('>4f',d[16:]))
def cons(w):
    D={}; nc=w[5]>>4&63
    for k in range(nc if w[8] else 0):
        d=S.rd(w[8]+32*k,32); D[d[:4].hex()]=(d[4:16].split(b'\0')[0].decode('latin1'),struct.unpack('>4f',d[16:]))
    return D
def img(a): return S.cs(u(a),70) if S.ok(a,4) and S.ok(u(a),70) else '?'
if A and A[0]=='sum':
    C=collections.Counter(); T=collections.defaultdict(collections.Counter); L=collections.Counter(); OT=collections.defaultdict(collections.Counter)
    for m,w,P in rows:
        c=cons(w); at=c.get('434a3351',(0,(0,0)))[1][:2]; pr='/'.join(sorted({p[0] for p in P.values()})); vp='/'.join(sorted({'%x'%p[1] for p in P.values()}))
        im=images(m,w); names=[]
        for b in im:
            h,_,_,a=struct.unpack('>4I',b[:16]); names.append((b[:4].hex(),a))
        C[pr,vp,'x'.join('%g'%x for x in at)]+=1; lv=c.get('4bfb8031',(0,None))[1]; L[pr,lv]+=1
        for h,a in names: T[pr][h]+=1
        for k,v in c.items():
            if k not in('434a3351','4bfb8031'): OT[v[0]+' '+k][tuple(round(x,4) for x in v[1])]+=1
    for k,v in sorted(C.items(),key=lambda t:(t[0][0],-t[1])): print(v,k)
    print(); [print(k,dict(v)) for k,v in T.items()]; print(); [print(v,k) for k,v in L.most_common(40)]; print(); [print(k,v.most_common(8)) for k,v in OT.items()]
if A and A[0]=='mask':
    C=collections.Counter(); D=collections.defaultdict(list)
    for m,w,P in rows:
        c=cons(w); at=c.get('434a3351',(0,(0,0)))[1][:2]; pr='/'.join(sorted({p[0] for p in P.values()}))
        for b in images(m,w):
            h,f,_,a=struct.unpack('>4I',b[:16])
            if h==0x34614347: C[pr,'x'.join('%g'%x for x in at),a]+=1; D[a].append(m)
    for (p,at,a),n in sorted(C.items(),key=lambda t:-t[1])[:60]: print(n,p,at,'%x'%a,S.rd(a,64).hex(' ',4),[S.cs(int(x),50) for x in S.words(a,16) if 0x30000000<=int(x)<0x3a000000])
