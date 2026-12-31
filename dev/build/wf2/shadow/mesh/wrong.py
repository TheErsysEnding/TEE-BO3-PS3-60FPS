import sys; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/mesh'); from cmpmesh import *
fa,fb,t=B[0],B[1],int(B[2]); ma,a,za,wa,ea,ca=run2(fa,t); mb,b,zb,wb,eb,cb=run2(fb,t); S=set()
for d in a:
    if d[14]==0x10845 and d[3] is not None and len(d[3])%3==0: S.update(tkey(world(d,d[3]).reshape(-1,9)).tolist())
for G,C,T,P,prim,pos,P0 in zb:
    vb=0x30000000+(G[0x1680]&0x7fffffff); base=G[0x181c]; bad=0
    for f,n in T:
        I=np.frombuffer(mb.rd(0x30000000+(base&0x7fffffff)+2*f,2*n),'>u2').astype(np.int64); lo,hi=int(I.min()),int(I.max()); W=np.frombuffer(mb.rd(vb+12*lo,12*(hi-lo+1)),'>u4').reshape(-1,3)[I-lo].reshape(-1,9).astype(np.uint64) if n%3==0 else None
        k=[x in S for x in tkey(W).tolist()] if W is not None else []
        if not all(k) or not k:
            bad+=1
            if bad<9: print('group base %x: piece at list %x n %d corners %d..%d (address %x..): right %d of %d'%(vb,0x30000000+(base&0x7fffffff)+2*f,n,lo,hi,vb+12*lo,sum(k),len(k)),I[:9])
    print('group',hex(vb),'pieces',len(T),'bad',bad)
