"""t_l5.py: surface with the screen of the thermal scope in the lists 3..5 and 10..12 (drawn behind step 23, get the copy as picture 14 hex): is the copy made?"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/nd']; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *
sn='fire'; S=Snap(sn); u=S.u32; m=machine(sn,True); hooks(m); r=m.call(sym['.ndz_end']); assert not r.abi; fd,vp=view(u); T=u(vp+1904); m.keep()
g=0x138aad8; k=int.from_bytes(S.rd(g+8,8),'big'); print('scope screen: key %016x sort %d, place %d'%(k,k>>58,k>>32&0xfff))
# the front end's own cut: list 2 (lit things) with this surface, sort >= 16 -> list 5
n=u(T+48*2+4); a=u(T+48*2); o=m.read(a+8*(n-1),8); m.write(a+8*(n-1),k.to_bytes(8,'big')); m.w32(T+48*2+4,n); r=m.call(0x41d134,T+48*2,T+48*5,16); print('list 2: %d -> %d, list 5: %d entries'%(n,m.r32(T+48*2+4),m.r32(T+48*5+4)), 'key %s'%m.read(m.r32(T+48*5),8).hex())
r=m.call(sym['.ndz_want'],vp,2); print('copy asked for: r3 = %d (reason %d)'%(r.r3,m.r32(WK+60)))
for i in (3,4,5,10,11,12,13):
    m.reset(); m.write(T+48*i,m.read(T+48*2,4)+(1).to_bytes(4,'big')); m.write(m.r32(T+48*2),k.to_bytes(8,'big')); r=m.call(sym['.ndz_want'],vp,2); print('  the same surface alone in list %d -> %d'%(i,r.r3))
