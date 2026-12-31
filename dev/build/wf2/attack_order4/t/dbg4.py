import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *; import skel
sc=Scene('r20'); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; rows=skel.rows_of(sc); BC=[]
for k,f in enumerate(sc.F): nb,mask=skel.bones(f); BC.append(command(fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
def data(q): [q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; q.fill(pool+ROOM,144*3800,0x11111111)
cu=AD['cull5']; EXTRA=command(cu,0,16,1,cu,(0,0,0),mark=MARK); q=Script(); q.seed(1,0); q.img('skin5'); q.img('lit5'); q.img('skin0')
R=[]
for t in range(6):
    q.fresh(); data(q); sc.limits(q); q.M(cu,open(H+'bin/cull5.bin','rb').read()); q.M(pool+HEAD,P32(pic-2,pic-2,0,0,0,0,0,0)); q.fill(pool+TABLE,0x8000,0x20000)
    if t==3: q.A(1); sc.lit(q,'lit5',2); q.run(0); q.fresh(); data(q); sc.limits(q); q.M(cu,open(H+'bin/cull5.bin','rb').read()); q.M(pool+HEAD,P32(pic-2,pic-2,0,0,0,0,0,0)); q.fill(pool+TABLE,0x8000,0x20000)
    q.A(1); [sc.bone(q,'skin5',c) for c in BC[:39]]; q.run(0); q.M(pool+HEAD+0x80,sc.cam); q.M(pool+HEAD+4,P32(pic)); q.A(1); sc.bone(q,'skin5',EXTRA); [sc.bone(q,'skin5',c) for c in BC[39:]]; q.run(0); q.D(pool+TABLE,0x8000); q.D(pool+ROOM,144*3800)
O,t,rc=go(q,sc.regs,'dbg4'); print(t[:300]); sl=sorted({e[0]>>5 for e in sc.E}); NN=0x20000000|(pool+TABLE+0x7ffc-0x30000000)
for k in range(6):
    T=np.frombuffer(O[2*k],'>u4'); a=np.frombuffer(O[2*k+1],'>u4').reshape(-1,36); b=np.frombuffer(O[1],'>u4').reshape(-1,36); z=np.argwhere(a!=b); print(k,'nothing left',sum(int(T[s])==NN for s in sl),'different matrix words',len(z))
