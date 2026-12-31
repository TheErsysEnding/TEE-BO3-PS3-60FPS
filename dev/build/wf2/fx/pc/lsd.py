import struct
for s in ('fire','r20'):
    d=open('@BO3@/build/wf2/fx/pc/ls_%s.bin'%s,'rb').read(); W=lambda a,n=4: ['%x'%x for x in struct.unpack_from('>%dI'%n,d,a)]
    print(s,'2d1c0',W(0x2d1c0),W(0x2d1d0))
    for p in struct.unpack_from('>4I',d,0x2d1c0):
        if 0x1000<p<0x3ff00: print('  %x:'%p,W(p&~3,20))
