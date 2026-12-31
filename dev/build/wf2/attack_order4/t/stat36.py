"""the live culling program: where are the statistics written? the extra job runs on one picture, then the memory 2c9e000..2ca0000 is compared"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); A=sys.argv[1:]; sys.argv=['x']; from h4 import *
for name in ('r20','fire'):
    sc=Scene(name,0); fd,pool,pic=sc.fd,sc.pool,sc.pic; cu=AD['cull5']; q=Script(); q.seed(1,0); q.img('skin5'); q.fresh(); q.fill(0x2c9e000,0x2000,0x5a5a5a5a); q.fill(0x2c9ee00,0x100,0); q.M(cu,open(H+'live4/cull.bin','rb').read()); sc.notes(q); sc.limits(q)
    for k in range(3): q.A(1); sc.bone(q,'skin5',command(cu,0,16,1,cu,(0,0,0),mark=MARK)); q.run(0)
    q.D(0x2c9e000,0x2000)
    O,t,rc=go(q,sc.regs,'stat36'); d=np.frombuffer(O[0],'>u4'); f=np.flatnonzero(d!=0x5a5a5a5a)*4+0x2c9e000; print(name,'result',rc,'changed or cleared %x..%x'%(f.min(),f.max()+4),'words with statistics',{'%x'%(0x2c9ee00+4*i):int(x) for i,x in enumerate(d[0xe00//4:0xf00//4]) if x})
