import struct, pickle, sys
L=open('@BO3@/build/wf2/post/nd/lit/spu/fail.ls','rb').read(); T=pickle.load(open('@BO3@/build/wf2/post/nd/lit/lit35.pkl','rb')); w=lambda a: struct.unpack_from('>I',L,a)[0]
sp=int(sys.argv[1],16); 
for i in range(12):
    up=w(sp)
    if not 0<up<0x40000 or up<=sp: break
    print('frame %x -> %x  return to %x : %s'%(sp,up,w(up+16),T.get(w(up+16)-4))); sp=up
