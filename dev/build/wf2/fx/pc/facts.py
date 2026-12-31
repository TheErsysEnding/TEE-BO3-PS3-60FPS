import sys,struct,json; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
import numpy as np
for sn in ('fire','r20c','r20'):
    S=Snap(sn); u=S.u32
    for FE in (0x1997400,0x1a8ac80):
        ib=u(FE+0xca210); print(sn,'FE %x -> index struct %x'%(FE,ib),['%x'%u(ib+4*k) for k in range(8)],'other',['%x'%u(FE+0xca220+4*k) for k in range(6)])
        # clouds in the frame data: 64 bytes at +86210
        for k in range(12):
            b=S.rd(FE+0x86210+64*k,64); f=struct.unpack('>14f',b[:56]); t=struct.unpack('>HHB3x',b[56:])
            if t[0]: print('   cloud',k,'quat',[round(x,3) for x in f[:4]],'origin',[round(x,1) for x in f[4:7]],'scale',round(f[7],1),'end',[round(x,1) for x in f[8:11]],'color %08x'%struct.unpack_from('>I',b,44)[0],'radius',f[12:14],'count,first,flag',t)
    v=u(0x1967880+108),u(0x1967880+112); print('  static buffers positions %x indices %x'%v,'first positions',struct.unpack('>9h',S.rd(0x30000000+(v[0]&0x7fffffff)+16,18)) if S.ok(0x30000000+(v[0]&0x7fffffff),32) else None,'indices',struct.unpack('>12H',S.rd(0x30000000+(v[1]&0x7fffffff),24)) if S.ok(0x30000000+(v[1]&0x7fffffff),32) else None)
    J=json.load(open('@BO3@/logs/snap/%s/snap.json'%sn))
    for a,n,f,o in J['regions']:
        a=int(a,16)
        if n>70000000: continue
        d=np.frombuffer(S.rd(a,n&~3),'>u4')
        for i in np.nonzero(d==0x0301cab0)[0]:
            e=a+4*int(i)-8; print('   word 0301cab0 at %x: entry'%(e+8),['%x'%x for x in struct.unpack('>5I',S.rd(e,20))],'header',S.rd(u(e+4),24).hex() if S.ok(u(e+4),24) else None)
