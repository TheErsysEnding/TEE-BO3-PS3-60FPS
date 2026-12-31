import sys; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/post/nd/lit']; from elfppc import Elf; import struct, json
E=Elf('@BO3@/build/bo3zmt35s.elf'); g=lambda a,n: b''.join(struct.pack('>I',E.u(a+4*i)) for i in range(n//4))
img=g(0xbe8680,32672); open(__file__[:-6]+'pat35.bin','wb').write(img); o=open('@BO3@/build/spe/r_shaderpatch.bin','rb').read(); D=[i for i in range(0,len(img),4) if img[i:i+4]!=o[i:i+4]]; P=[]
for i in D:
    if P and i-P[-1][1]<=16: P[-1][1]=i
    else: P.append([i,i])
print(len(img),len(o),'changed',[('%x'%a,'%x'%(b+4)) for a,b in P]); print('stub',img[0x5900:0x5990].hex(' ',4)); h=g(0xdc8400,64); print('head',h.hex(' ',4)); w=struct.unpack('>32I',img[0x5900:0x5980])
print('record 1cc5ae8',['%x'%(E.u(0x1cc5ae8+4*i) or 0) for i in range(-4,8)])
