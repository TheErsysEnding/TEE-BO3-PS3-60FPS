"""t2.py snap stage [cur]: the whole chain calm: all figures noted -> extra job of the bone program (version 4) -> drawing job of version 4; the chip model compares it with the original program"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *
name,st=sys.argv[1],int(sys.argv[2]); sc=Scene(name,'cur' in sys.argv); m=sc.m; F=sc.F; fd,pool,pic=sc.fd,sc.pool,sc.pic
if __name__=='__main__':
    V=sys.argv[sys.argv.index('v')+1] if 'v' in sys.argv else '4'; q=Script(); q.seed(1,0); [q.img(k,points=PT if k[:3]=='lit' else {}) for k in ('lit0','lit'+V,'skin'+V)]; cu=AD['cull'+V]
    q.A(0); sc.lit(q,'lit0',st); q.run(0); a=sc.stream(st); q.keep(0); q.chip(0,a); q.info(); q.fresh()
    q.M(cu,open(H+'bin/cull%s.bin'%V,'rb').read()); sc.notes(q); sc.limits(q); q.A(1); sc.bone(q,'skin'+V,command(cu,0,16,1,cu,(0,0,0),mark=MARK)); q.run(0); q.D(pool+HEAD,0x100); q.D(pool+TABLE,0x8000); q.D(fd+0xda260,16); q.D(pool+sc.used,0x60000); q.M(BASE[0][0],P32(0)); q.A(0); sc.lit(q,'lit'+V,st); q.run(0); q.keep(1); q.chip(1,a); q.info(); q.compare(0,1)
    O,t,rc=go(q,sc.regs,'t2',dict(JUMPS=1) if 'jumps' in sys.argv else {},ok=(0,4)); print(name,st,'result',rc); print(t[:1500]) if rc else print(t.strip()[-700:])
    (La,wa,ja,ca,ea),ia,hd,tb,cnt,mem,(Lb,wb,jb,cb,eb),ib=O[:8]; tb=np.frombuffer(tb,'>u4').astype(np.int64); h=struct.unpack('>5I',hd[:20]); print('line',h,'table',collections.Counter('none' if w&8 else 'late' if w==0x20000 else 'list' for w in tb[[e[0]>>5 for e in sc.E]].tolist()),'lists %x bytes'%(struct.unpack('>4I',cnt)[2]-sc.used),'extra job instructions',ib[1][0])
    if len(O)>8: M=O[8]; print('draws',len(M),'figures',(M[:,0]>=0).sum(),'left out',(M[:,2]<0).sum())
    if 'calls' in sys.argv:
        f=lambda c: ['%s%x'%('bones ' if pool+ROOM<=x<pool+0x400000 else '',x) for x in c]; k=[i for i in range(len(M)) if M[i][0]>=0][-10:]
        for i in k: j=M[i][2]; print(i,j,'key %x'%(4*M[i][1]),'A calls',f(La[i][6]),'hi %x'%La[i][3],'' if j<0 else ('B calls',f(Lb[j][6]),'hi %x'%Lb[j][3]))
