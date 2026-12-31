import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *; import skel
sc=Scene('r20'); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; rows=skel.rows_of(sc); BC=[]
for k,f in enumerate(sc.F): nb,mask=skel.bones(f); BC.append(command(fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
def data(q): [q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; q.fill(pool+ROOM,144*3800,0x11111111)
q=Script(); q.seed(1,0); q.img('skin0'); q.img('skin3'); q.img('lit0',points=PT)
for p in ('skin0','skin0','skin3','skin0'):
    q.fresh(); data(q)
    if p=='skin3': sc.limits(q); q.M(AD['cull3'],open(H+'bin/cull3.bin','rb').read()); q.M(pool+HEAD,P32(pic-2,pic-2,0,0))
    q.A(1); [sc.bone(q,p,c) for c in BC]; q.run(0); q.D(pool+ROOM,144*3800); q.info()
O,t,rc=go(q,sc.regs,'dbg5'); a=[np.frombuffer(O[2*i],'>u4').reshape(-1,36) for i in range(4)]; print(t[:300])
for i in (1,2,3):
    z=np.argwhere(a[0]!=a[i]); print(i,'different words',len(z),sorted(set(z[:,0].tolist()))[:10])
p=110; print(['%08x'%int(x) for x in a[0][p]]); print(['%08x'%int(x) for x in a[2][p]])
print([[int(x) for x in O[2*i+1][1]] for i in range(4)])
