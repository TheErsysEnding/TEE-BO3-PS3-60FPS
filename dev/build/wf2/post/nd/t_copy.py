"""t_copy.py [r20|fire]: the copy function 3cdba8 in the interpreter: with a reader the same commands as the game, without one no draw and no change of the surface; mode 20: one wait more"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *; from t_stream import cmds
for sn in (A or ('fire','r20')):
    S=Snap(sn); u=S.u32; fd,vp=view(u); Z=0x40100000; out={}
    for new in (0,1):
        m=machine(sn,False)
        if new: hooks(m); r=m.call(sym['.ndz_end']); assert not r.abi
        if TALL:                                                              # the part fixp looks at the game's program in the chip memory: taken from the recording frame1 (version 19, programs of the game)
            sys.path.insert(0,'@BO3@/build/wf2/post'); import pm; F1=globals().setdefault('F1',pm.M('frame1',None)); m.map(0xc31f0000,0x10000); m.write(0xc31f0000,bytes(F1.rd(0xc31f0000,0x10000)))
        ctx=m.r32(0xa79bd4); c=m.r32(ctx+160); m.map(Z,0x100000); m.w32(c+8,Z); m.w32(c+4,Z+0x80000); m.hook(0xa3b684,ret=0,log=False)
        def run(n,mode=0):
            m.reset(); 
            if new: m.w32(WK,mode)
            p=m.r32(c+8); r=m.call(0x3cdba8,vp,n); assert not r.abi and r.stop=='ret',(r,r.abi); b=m.read(p,m.r32(c+8)-p) if m.r32(c+8)>p else b''; g=m.r32(0x195b7f0+6008)
            if new: m.w32(WK,0)
            return cmds(b),r.n,g
        m.keep(); run(1)      # the first call after the snapshot
        for n in (0,1,2,3):
            for mode in ((0,1,16,32) if new else (0,)): out[new,n,mode]=run(n,mode)
        m.close()
    f=lambda L:[('%x'%(h&0x3fffc),len(v)) for h,v in L]
    for n in (0,1,2,3):
        a=out[0,n,0]; print(sn,'n=%d: game %d commands, %d draws | new %d, %d draws | off %s | copy always %s'%(n,len(a[0]),sum(h&0x3fffc==0x41808 and v!=(0,) for h,v in a[0]),len(out[1,n,0][0]),sum(h&0x3fffc==0x41808 and v!=(0,) for h,v in out[1,n,0][0]),'the same commands' if out[1,n,1][0]==a[0] else 'DIFFERENT','the same commands' if out[1,n,16][0]==a[0] else 'DIFFERENT'),'| instructions',a[1],out[1,n,0][1],'| new n=%d = game n=%d:'%(n,n&1),out[1,n,0][0]==out[0,n&1,0][0])
        L=list(out[1,n,32][0]); w=[i for i,(h,v) in enumerate(L) if h==0x40110 and v==(0,)]; b=[i for i,(h,v) in enumerate(out[1,n,0][0]) if h==0x40110 and v==(0,)]; print('      mode 20: commands %d, waits %s (without: %s), the rest the same: %s'%(len(L),w,b,[x for i,x in enumerate(L) if i not in w]==[x for i,x in enumerate(out[1,n,0][0]) if i not in b]))
