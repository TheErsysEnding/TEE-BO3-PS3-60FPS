"""fxdef5.py: all effect elements of the map -> x/elems.pkl [(effect name, element number, address, 540 bytes, [materials])]; statistics of the atlas bytes"""
from fxlib import *; import numpy as np, fxmat0
S=snap(); u=S.u32; R=fxmat0.rows(); M={r[0]:r for r in R}; HM={a:m for a,m in pickle.load(open(D+'x/mhits.pkl','rb'))}
if len(sys.argv)>1 and sys.argv[1]=='raw':
    for i in range(int(sys.argv[2]),int(sys.argv[2])+3):
        a=0x1490b84+0x50*i; w=[int(x) for x in S.words(a,20)]; print('%x'%a,S.cs(w[0],60),' '.join('%08x'%x for x in w))
        for x in w[1:]:
            if 0x30000000<=x<0x3a000000: print('    ->%x'%x,' '.join('%08x'%int(y) for y in S.words(x,16)))
    sys.exit()
def effects():
    O=[]; free=set(); f=u(0x14f2780+24*0x27+20)
    while f: free.add(f); f=u(f)
    for i in range(1000):
        a=0x1490b84+0x50*i
        if a in free: continue
        w=[int(x) for x in S.words(a,20)]
        if 0x30000000<=w[0]<0x3a000000: O.append((a,S.cs(w[0],80),w))
    return O
if __name__=='__main__':
    E=effects(); print(len(E),'effects'); C=collections.Counter()
    for a,n,w in E:
        for k,x in enumerate(w):
            if 0x30000000<=x<0x3a000000: C[k]+=1
    print('pointers at word',C)
    EL=[]; bad=0; T=collections.Counter(); inside=set()
    for a,n,w in E:
        cnt=[w[2]>>16,w[2]&0xffff,w[3]>>16,w[3]&0xffff]; k=sum(cnt[:4])
        if not k: continue
        if not S.ok(w[7],0x21c*k): bad+=1; continue
        for i in range(k):
            b=S.rd(w[7]+0x21c*i,0x21c); v=struct.unpack('>I',b[0xe0:0xe4])[0]; ty,nv=b[0xc8],b[0xc9]; L=[]
            if nv==1: L=[v]
            elif nv>1 and S.ok(v,64*nv): L=[u(v+64*q) for q in range(nv)]
            EL.append((n,i,w[7]+0x21c*i,b,L)); T[ty,nv]+=1
            for q in range(135): inside.add(w[7]+0x21c*i+4*q)
            if nv>1:
                for q in range(16*nv): inside.add(v+4*q)
    print(len(EL),'elements, bad',bad,'type/visuals',sorted(T.items())[:60]); mm=[x for x in EL if any(m in M for m in x[4])]; print(len(mm),'elements with effect materials'); miss=[a for a in HM if 0x30000000<=a<0x3a000000 and u(a-4)!=6 and a not in inside]; print(len(miss),'pointers to effect materials outside of these elements',['%x'%a for a in miss[:20]])
    B=collections.Counter((x[3][0xbc]&0xff,x[3][0xbe]) for x in mm); print('atlas byte 0 (flags), byte 2 (fps):',B.most_common(60)); pickle.dump(EL,open(D+'x/elems.pkl','wb'))
    print(collections.Counter(tuple(x[3][0xbc:0xc4]) for x in mm).most_common(30))
