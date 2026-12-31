"""t_copy.py [r20|fire]: the copy function 3cdba8 and the two small places in the interpreter: with a reader the same commands as the game, without one no draw and no change of the surface; the small places keep all registers that are needed"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *; from t_stream import cmds
for sn in (A or ('fire','r20')):
    S=Snap(sn); u=S.u32; fd,vp=view(u); Z=0x40100000; out={}
    for new in (0,1):
        m=machine(sn,False)
        if new: hooks(m); r=m.call(sym['.ndz_end']); assert not r.abi
        ctx=m.r32(0xa79bd4); c=m.r32(ctx+160); m.map(Z,0x100000); m.w32(c+8,Z); m.w32(c+4,Z+0x80000); m.hook(0xa3b684,ret=0,log=False)
        def run(n,mode=0):
            m.reset(); 
            if new: m.w32(WK,mode)
            p=m.r32(c+8); r=m.call(0x3cdba8,vp,n); assert not r.abi and r.stop=='ret',(r,r.abi); b=m.read(p,m.r32(c+8)-p) if m.r32(c+8)>p else b''; g=m.r32(0x195b7f0+6008)
            if new: m.w32(WK,0)
            return cmds(b),r.n,g
        m.keep(); run(1)      # the first call after the snapshot
        for n in (0,1,2,3):
            for mode in ((0,1,16) if new else (0,)): out[new,n,mode]=run(n,mode)
        if new:
            m.reset(); R=ppcrun.Regs(); R.r[26]=vp; x=[0x1111*i for i in range(32)]
            r=m.call(sym['.ndz_key'],regs={'r26':vp,'r24':0x24242424,'r25':0x25252525}); ch=[(hex(a),o.hex(),b.hex()) for a,o,b in m.changed()]; print(sn,'place 3ce7a0: r3 right',r.r3==u(vp+1904),'| written',ch,'expected at %x'%(u(vp+1908)+3960),'| view byte %02x'%S.u8(vp+1916),r.abi)
            st=Z+0x90000; m.w32(st+160,c)
            for md in (0,32):
                m.reset(); m.w32(WK,md); m.w32(st+160,c); p=m.r32(c+8); r=m.call(sym['.ndz_bar'],regs={'r30':(0x195b7f0<<32)|st,'r29':0x195b7f0}); print('   place 3d001c, mode %x: r3 %x, commands'%(md,r.r3),[hex(v) for v in m.r32(p,2)] if m.r32(c+8)>p else 'none',r.abi); m.w32(WK,0)
        m.close()
    f=lambda L:[('%x'%(h&0x3fffc),len(v)) for h,v in L]
    for n in (0,1,2,3):
        a=out[0,n,0]; print(sn,'n=%d: game %d commands, %d draws | new %d, %d draws | off %s | copy always %s'%(n,len(a[0]),sum(h&0x3fffc==0x41808 and v!=(0,) for h,v in a[0]),len(out[1,n,0][0]),sum(h&0x3fffc==0x41808 and v!=(0,) for h,v in out[1,n,0][0]),'the same commands' if out[1,n,1][0]==a[0] else 'DIFFERENT','the same commands' if out[1,n,16][0]==a[0] else 'DIFFERENT'),'| instructions',a[1],out[1,n,0][1],'| new n=%d = game n=%d:'%(n,n&1),out[1,n,0][0]==out[0,n&1,0][0])
