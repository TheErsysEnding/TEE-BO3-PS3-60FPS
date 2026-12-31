"""objs.py rec..: every write of the report object (1a8), the semaphore object (1a4), reports (1800), counter reset (17c8), counter on (17cc), condition (1e98), labels (1d6c 1d70 1d74 64 68 6c), user (eb00..) in order of the stream,
runs of the same kind joined; with the step number; and whether the command lies inside a CALLed or jumped list"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
W={0x1a8,0x1a4,0x1800,0x17c8,0x17cc,0x1e98,0x1d6c,0x1d70,0x1d74,0x60,0x64,0x68,0x6c,0x1a0,0x194,0x198,0x18c,0x188,0x1b4,0x1b8,0x184,0x1a0,0x1a8,0x1ac}
for rec in sys.argv[1:]:
    m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; last=None; cnt=0; out=[]; tot=collections.Counter()
    print('=====',rec,[hex(x) for x in m.h],'starts',[hex(h) for h in H])
    for a,me,V in walk(m,H[0]):
        if isinstance(me,str): print('END',hex(a),me); break
        if me>=0x20000: continue
        non=me>>16; r0=me&0xffff
        for i,v in enumerate(V):
            r=r0 if non else r0+4*i
            if r not in W and not 0xe000<=r<0xf000: continue
            tot[r]+=1
            if r==0x1800:
                q=((v&0xffffff)>>4); k=q-base-slot*96
                if 0<=k<96: key=('step report type %x'%(v>>24)); st=k//2 if k%2==0 else st; det='%s %d %s'%(key,k//2,'begin' if k%2==0 else 'end')
                else: det='report type %x n %s'%(v>>24,'<2048' if q<2048 else '<8192' if q<8192 else '8192..16383' if q<16384 else '16384..20479' if q<20480 else '20480..28671' if q<28672 else '28672..32767' if q<32768 else '>=32768')
            elif r==0x1e98:
                q=((v&0xffffff)>>4); det='cond mode %x n %s'%(v>>24,'0' if q==0 else '<2048' if q<2048 else '<8192' if q<8192 else '8192..16383' if q<16384 else '16384..20479' if q<20480 else '20480..28671' if q<28672 else '28672..32767' if q<32768 else '>=32768')
            elif r in (0x1a8,0x1a4,0x64,0x1d6c,0x194,0x198,0x18c,0x188,0x1b4,0x1b8,0x184,0x1a0): det='%x = %x'%(r,v)
            else: det='%x'%r
            t=(st,det)
            if t==last: cnt+=1
            else:
                if last: out.append((last,cnt,a0))
                last=t; cnt=1; a0=a
    if last: out.append((last,cnt,a0))
    print({'%x'%k:v for k,v in sorted(tot.items())})
    # joined view: per step a counter of details, 1a8 / 1a4 changes in order
    S=collections.OrderedDict()
    for (s,d),c,a in out: S.setdefault(s,collections.Counter())[d]+=c
    for s,c in S.items(): print('step',s,dict(c))
    print('order of 1a8 writes:',[(s,d,hex(a)) for (s,d),c,a in out if d.startswith('1a8')])
