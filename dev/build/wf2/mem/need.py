"""need.py rec: figure surfaces of step 15 and 14: how many of the 144 byte pieces of the bone matrices are called now, how many the surface needs, how many its visible triangles need (lists of order)"""
import sys, pickle, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); L=pickle.load(open('@BO3@/build/wf2/order/new_%s.pkl'%rec,'rb'))
H=starts(m); base,slot=m.h[14],m.h[15]; u=m.u; R={}; st=-1; dr=-1; pal=None; rows=[]; cnt=collections.Counter()
def blk(t):
    n=0; q=t; r=[]
    while True:
        w=u(q)
        if w==0x20000: return n+1,r
        k=w>>18&0x7ff; me=w&0xfffc
        if me==0x1efc: r.append((u(q+4),(k-1)//4,q+8))
        n+=1+k; q+=4+4*k
bones=lambda a,n: np.frombuffer(m.b(a,n),np.uint8)
idxl=[]
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    if me==0x20001:
        t=V[0]
        if st in (14,15) and u(t)&0xfffc==0x1efc and u(t+4)<372: pal=(t,)+blk(t); 
        continue
    if me==0x20000: continue
    ni=me>>16; x=me&0xffff
    for k,v in enumerate(V):
        r=x if ni else x+4*k; R[r]=v
    if x==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96:
            if q%2==0: st=q//2; dr=-1
            else: st=-1
    if x==0x1808 and V[0]: dr+=1; idxl=[]
    if x==0x1824 and st in (14,15): idxl+=list(V)
    if x==0x1808 and not V[0] and st in (14,15):
        if R.get(0x177c,0)&0xff==0x47 and pal:
            wo,bo=R[0x16b8]&0x7fffffff,R[0x16bc]&0x7fffffff; key=(st,dr)
            # number of corners: read the index list
            n=sum((w>>24)+1 for w in idxl); ia=(R[0x181c]&0x7fffffff); io=m.base if R[0x181c+4]&1 else 0xc0000000
            b=m.b(io+ia+2*(idxl[0]&0xffffff),2*n)
            if b is None: cnt['index list not recorded']+=1; continue
            I=np.frombuffer(b,'>u2').astype(int); mx=I.max()+1; W=m.b(m.base+wo,8*mx) if R[0x16b8]>>31 else m.b(0xc0000000+wo,8*mx)
            if W is None: cnt['weights not recorded']+=1; continue
            W=np.frombuffer(W,np.uint8).reshape(-1,8)
            def pieces(ix):
                q=W[np.unique(ix)]; s=set(q[:,4:][q[:,:4]>0].tolist()); return s,{(3*z+i)>>3 for z in s for i in range(3)}
            ba,pa=pieces(I); v=L.get(key)
            if v is None: cnt['no list of order']+=1; bv,pv=ba,pa; nt=n//3
            else:
                nt=len(v); bv,pv=pieces(np.asarray(v).ravel()) if nt else (set(),set())
            rows.append((st,dr,n//3,nt,pal[1],len(pal[2]),len(ba),len(pa),len(bv),len(pv),pal[0]))
print(rec,dict(cnt),'figure surfaces',len(rows))
for s in (14,15):
    X=[r for r in rows if r[0]==s]; V=[r for r in X if r[3]>0]
    if not X: continue
    print('step',s,': surfaces',len(X),'with visible triangles',len(V),'| all: words called',sum(r[4] for r in X),'| visible ones: words called',sum(r[4] for r in V),'pieces called',sum(r[5] for r in V),'needed by the surface',sum(r[7] for r in V),'(words %d)'%sum(34*r[7] for r in V),'needed by visible triangles',sum(r[9] for r in V),'(words %d)'%sum(34*r[9] for r in V),'different models',len({r[10] for r in V}))
    print('    bones of a surface',sorted(r[6] for r in V))
    print('    pieces of a surface',sorted(r[7] for r in V))
    print('    pieces for visible triangles',sorted(r[9] for r in V))
    # calls again of the same palette directly before
    print('    same matrices as the surface before (visible ones only)',sum(V[i][10]==V[i-1][10] for i in range(1,len(V))))
pickle.dump(rows,open('need_%s.pkl'%rec,'wb'))
