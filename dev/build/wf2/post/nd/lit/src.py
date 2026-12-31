import struct, sys; sys.path[:0]=['@BO3@/build/wf2/post/nd/lit']; from jr import Mem
L=open('@BO3@/build/wf2/post/nd/lit/spu/fail.ls','rb').read(); w=lambda a: struct.unpack_from('>I',L,a)[0]
s=0x3e090
for sn in ('fire','r20'):
    m=Mem(sn); g=0x195b7f0; fd=m.u(g+6248); view=m.u(fd+0xda2cc); inp=m.u(view+1908); print(sn,'global source %x fd %x view %x input %x'%(g,fd,view,inp))
    for n in (0x12,0x13,0x14,0x15,0x16):
        print('  picture %02x: job: pointer %08x byte %02x key %08x %08x | global: pointer %08x byte %02x key %08x %08x | input: pointer %08x byte %02x key %08x %08x'%(n,w(s+5584+4*n),L[s+5788+n],w(s+5840+8*n),w(s+5844+8*n),m.u(g+5584+4*n),int(m.arr(g+5788+n,1,'u1')[0]),m.u(g+5840+8*n),m.u(g+5844+8*n),m.u(inp+3536+4*n),int(m.arr(inp+3740+n,1,'u1')[0]),m.u(inp+3792+8*n),m.u(inp+3796+8*n)))
