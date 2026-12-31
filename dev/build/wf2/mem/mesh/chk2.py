import sys; from job import *; from list19 import draws
for rec in ('frame3','frame2'):
    m=Mem(rec); H=heads(m,POOL[rec],USED[rec]); C=collections.Counter(); D=collections.Counter(); par=0; gaps=[]; last=None; tot=0
    for d in draws(m,H[19]):
        r=d['r']; g=lambda x:r[x>>2]
        if g(0x1740)!=0x12842: continue
        t=sum(c for _,c in d['rng']); ix=struct.unpack('>%dH'%t,m.b(0xc0000000+g(0x181c)+2*d['rng'][0][0],2*t)); K=[ix[i]//4 for i in range(0,t,6)]; tot+=len(K)
        for k in K:
            v=m.b(0xc0000000+g(0x1680)+160*k,160); P=[struct.unpack('>4f',v[40*i:40*i+16]) for i in range(4)]; c=[v[40*i+16:40*i+20] for i in range(4)]; u=[v[40*i+20:40*i+28] for i in range(4)]; n=[v[40*i+36:40*i+40] for i in range(4)]; x=[v[40*i+28:40*i+36] for i in range(4)]
            C['w '+str([p[3] for p in P])]+=1; C['colour same %s, attr9 same %s, other same %s'%(len(set(c))==1,len(set(n))==1,len(set(x))==1)]+=1; D[n[0].hex()]+=1; C['+28.. '+x[0].hex()]+=1
            par=max(par,max(abs(P[0][q]+P[2][q]-P[1][q]-P[3][q])/(1e-9+max(abs(P[i][q]-P[1][q]) for i in (0,2,3))) for q in range(3)))
        gaps.append((K[0],len(K)))
    print(rec,tot,dict(C.most_common(12)),D.most_common(12),'parallelogram error rel. %g'%par); print(gaps[:70])
