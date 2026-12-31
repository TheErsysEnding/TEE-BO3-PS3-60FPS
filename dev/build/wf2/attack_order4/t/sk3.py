import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *; import skel
sc=Scene('r20'); rows=skel.rows_of(sc); 
def run(prog,seed,mode):
    q=Script(); q.seed(seed,mode); q.img(prog); n=sc.pool+ROOM; q.fill(n,144*3800,0x11111111); 
    if prog!='skin0': sc.limits(q); q.M(AD['cull'+prog[-1]],open(H+'bin/cull%s.bin'%prog[-1],'rb').read()); q.M(sc.pool+HEAD,P32(sc.pic-2,sc.pic-2,0,0))
    for k,f in enumerate(sc.F): q.M(skel.DATA+skel.STEP*k,rows[k].astype('>f4').tobytes())
    q.A(1)
    for k,f in enumerate(sc.F): nb,mask=skel.bones(f); sc.bone(q,prog,command(sc.fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
    q.run(0); q.D(n,144*3800); O,t,rc=go(q,sc.regs,'sk3'); return np.frombuffer(O[0],'>u4').reshape(-1,36)
a=run('skin0',1,0); b=run('skin0',2,0); c=run('skin3',3,0); d=run('skin4',4,0); e=run('skin0',5,1); f_=run('skin4',6,2)
for n,x in (('other seed',b),('skin3',c),('skin4',d),('late',e),('skin4 random',f_)): z=np.argwhere(a!=x); print(n,'different words',len(z),'pieces',sorted(set(z[:,0].tolist()))[:20])
z=np.argwhere(a!=b)
for k,f in enumerate(sc.F):
    for e in f:
        p0=e[1]>>7; p1=p0+(48*e[3]+127)//128; y=[(int(p)-p0,int(w)) for p,w in z if p0<=p<p1]
        if y: print('figure',k,'entry',hex(e[0]),'bones',e[3],'first',e[4],'of',skel.bones(f)[0],'surface',hex(e[2]),'words',y[:12], 'matrix numbers',sorted({(q*32+(w-4))//12 for q,w in y if w>=4})[:20]); break
