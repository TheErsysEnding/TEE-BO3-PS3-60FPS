# copy of attack_models_b/v4/mkscene.py, writes only into my own folder
"""mkscene.py snap [cur] [v]: the memory of one picture as the drawing job r_draw_lit finds it when version v (4, 5) of order's figure lists is built in: all bone jobs and the extra job really run (simulator of attack_order4),
then the command memory and the block of the picture are written to run/<snap>_<fd>_<v>.pool / .fd, and run/<snap>v<v>_<0|1>.txt = memory list for my strict simulator lit2/spe (0 = the block of the snapshot, 1 = the other one)"""
import sys; A=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *; HB=H; import skel
v=next((a for a in A if a in '3456'),'4'); cur='cur' in A; sc=Scene(A[0],cur); fd,pool,pic=sc.fd,sc.pool,sc.pic; rows=skel.rows_of(sc); q=Script(); q.seed(1,0); q.img('skin'+v); q.fresh(); sc.limits(q)
[q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; q.fill(pool+ROOM,144*3800,0x11111111); q.M(AD['cull'+v],open(HB+'bin/cull%s.bin'%v,'rb').read())
q.M(pool+HEAD,P32(pic-2,pic-2,0,0,0,0,0,0)); q.M(pool+NONEP,P32(0x20000)); q.fill(pool+TABLE,0x8000,0x20000); q.A(1)
for k,f in enumerate(sc.F): nb,mask=skel.bones(f); sc.bone(q,'skin'+v,command(fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
q.run(0); q.M(pool+HEAD+0x80,sc.cam); q.M(pool+HEAD+4,P32(pic)); q.D(pool+HEAD,0x100); q.A(1); cu=AD['cull'+v]; sc.bone(q,'skin'+v,command(cu,0,16,1,cu,(0,0,0),mark=MARK)); q.run(0); q.D(pool,0x400000); q.D(fd,0xdb000)
O,txt,rc=go(q,sc.regs,'mk'+sc.name,dict(SECS=300)); print(txt.strip()[:600] or 'no message'); P,F=O[1],O[2]; n='%s_%x_%s'%(sc.name,fd,v); open('@BO3@/build/wf2/sim/near/v4/run/%s.pool'%n,'wb').write(P); open('@BO3@/build/wf2/sim/near/v4/run/%s.fd'%n,'wb').write(F)
T=np.frombuffer(P[TABLE:TABLE+0x8000],'>u4'); print(n,'pool %x pic %d'%(pool,pic),'head',np.frombuffer(P[HEAD:HEAD+32],'>u4'),'table: words that are not 20000:',int((T!=0x20000).sum()),'ready commands',int(((T>>28==2)&(T&3==0)).sum()),'nothing left',int(((T>>28==2)&(T&3==0)&((T&0x1fffffff)==((pool+NONEP)&0x1fffffff))).sum()))
D=C='@BO3_WSL@/build/wf2/sim/near/v4/run/'; src={'r20':'r20c33','fire':'fire33'}[sc.name]; t=open('@BO3@/build/wf2/attack_models_b/sim/run/%s.txt'%src).read()
ov=[(pool,0x400000,D+n+'.pool'),(fd,0xdb000,D+n+'.fd')]; L=[(f,int(a,16),int(l,16),int(o,16)) for f,a,l,o in (x.split() for x in t.split('\n') if x.strip())]
for a,l,f in ov:                                     # cut the place out of the regions, nothing may lie twice (the simulator looks into the region it used last first)
    R=[]
    for g,b,m,o in L:
        if b+m<=a or a+l<=b: R.append((g,b,m,o)); continue
        if b<a: R.append((g,b,a-b,o))
        if a+l<b+m: R.append((g,a+l,b+m-a-l,o+a+l-b if g!='-' else 0))
    L=R+[(f,a,l,0)]
open('@BO3@/build/wf2/sim/near/v4/run/%sv%s_%d.txt'%(sc.name,v,0 if cur else 1),'w',newline='\n').write(''.join('%s %x %x %x\n'%x for x in L))
