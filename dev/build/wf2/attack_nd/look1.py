import sys; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
for sn in ('fire','r20'):
    S=Snap(sn); u=S.u32; fd=u(0x195b7f0+6248); vp=u(fd+0xda2cc); inp=u(vp+1908); T=u(vp+1904)
    print(sn,'fd %x view %x input %x lists %x par %x'%(fd,vp,inp,T,u(vp+1884)))
    print(' view bytes 1916..1960:',S.rd(vp+1916,44).hex(' '),'| 2170..2190:',S.rd(vp+2168,24).hex(' '))
    for o in range(3840,4300,4):
        v=u(inp+o)
        if v: print('  inp+%d (src %d): %08x'%(o,o+2048,v),end='')
    print()
    print(' lists:',[(i,u(T+48*i+4),[hex(x) for x in S.words(T+48*i,12)][2:]) for i in range(24) if u(T+48*i+4)])
