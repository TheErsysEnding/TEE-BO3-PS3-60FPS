"""wmem.py: how much memory would finished world coordinates need? For every draw of the sun lists 23 / 24 with the normal placement program: triangles that can give a texel, their corners.  SNAP=r20|fire python wmem.py save ; python wmem.py show"""
import os, sys, pickle, collections, numpy as np; sys.path[:0]=['@BO3@/build/wf2/shadow/cut','@BO3@/build/wf2/shadow']; A=sys.argv[1:]; S=os.environ.get('SNAP','r20'); O='@BO3@/build/wf2/shadow/world/run/wmem_%s.pkl'
if A[0]=='save':
    sys.argv=['x']; import cmpcut as K; P='@BO3@/build/wf2/shadow/cut/run/out/base33ref_%d_0.bin'; R=[]
    for t in (23,24):
        m,D,nw,end=K.run(P%t,t); pc=collections.Counter(d[9] for d in D); print(S,t,len(D),'draws',end,[('%x'%k if k else k,v) for k,v in pc.most_common(6)])
        for d in D:
            if d[3] is None or len(d[3])%3: R.append((t,None,len(d[3]) if d[3] is not None else d[2],0,0,0,d[9],None)); continue
            u,inv=np.unique(d[3],return_inverse=True)
            if 4*376 not in d[5] or d[9] not in (0x304e7950,0x31ba12f0): R.append((t,None,d[2],0,0,len(u),d[9],None)); continue
            X,Y,H=K.corners(d,u); T=inv.reshape(-1,3); out=np.zeros(len(T),np.int64); K.check(X,Y,T,1 if d[6] else 0,1/128,out); k=out==0; g=T[k]; n=len(g); uc=np.unique(g)
            # corners at the same place count once
            pos=np.frombuffer(K.V_.rd(0x30000000+(d[4]&0x7fffffff)+8*(int(u.min())+d[8]),8*int(u.max()-u.min()+1)),'>u2').reshape(-1,4)[u-u.min()][:,:3]; um=len(np.unique(pos[uc],axis=0)) if n else 0
            key=(d[1]&0x7fffffff,d[2],d[4],tuple(d[5][q] for q in range(4*376,4*380)),tuple(d[5][q] for q in range(4*392,4*393)),d[6]); R.append((t,key,d[2],n,len(uc),len(u),d[9],um))
    pickle.dump(R,open(O%S,'wb')); print(len(R))
else:
    Z={s:pickle.load(open(O%s,'rb')) for s in ('r20','fire')}
    for s,R in Z.items():
        for t in (23,24):
            Q=[r for r in R if r[0]==t]; print('%s list %d: %d draws, %d without a key (%d indices)'%(s,t,len(Q),sum(r[1] is None for r in Q),sum(r[2] for r in Q if r[1] is None)))
            for nm,f in (('< 64 indices',lambda r:r[2]<64),('64..383',lambda r:64<=r[2]<384),('384..',lambda r:r[2]>=384),('all',lambda r:1)):
                q=[r for r in Q if r[1] and f(r)]; e=[r for r in q if r[3]]; tri=sum(r[3] for r in q); c=sum(r[7] for r in q); c1=sum(r[4] for r in q)
                print('   %-13s %5d draws, %4d empty, triangles %6d -> %6d, corners %6d (same place once %6d), memory %7d + %7d = %7d bytes; per draw left %5.1f tri %5.1f corners'%(nm,len(q),len(q)-len(e),sum(r[2] for r in q)//3,tri,c1,c,12*c,6*tri,12*c+6*tri,tri/max(1,len(e)),c/max(1,len(e))))
    a={(r[0],r[1]):r for r in Z['r20'] if r[1]}; b={(r[0],r[1]):r for r in Z['fire'] if r[1]}; g=a.keys()&b.keys(); print('same things in both recordings:',len(g),'of',len(a),len(b),'bytes in both',sum(12*a[k][7]+6*a[k][3] for k in g),'only r20',sum(12*a[k][7]+6*a[k][3] for k in a.keys()-g),'only fire',sum(12*b[k][7]+6*b[k][3] for k in b.keys()-g))
