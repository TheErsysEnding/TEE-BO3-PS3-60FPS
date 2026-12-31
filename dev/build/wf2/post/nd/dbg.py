import sys; sys.argv=['x']; from ndlib import *
for sn in ('r20','fire'):
    S=Snap(sn); u=S.u32; m=machine(sn,False)
    for i in range(34):
        e=0xa7932c+60*i; d=u(e+28); dm=m.r32(e+28); print(sn,i,S.cs(u(e),30),'descriptor %x / %x'%(d,dm),'function %x / %x'%(u(d) if d else 0,m.r32(dm) if dm else 0),'gets copy',u(e+56)) if d and (u(d)!=m.r32(dm) or i in (1,2)) else None
    print([('%x'%a,'%x'%(a+n)) for a,n,_,_ in S.R][:12]); m.close()
import struct
E=open('@BO3@/build/bo3zmt35s.elf','rb').read(); T=[struct.unpack_from('>2I6Q',E,struct.unpack_from('>Q',E,32)[0]+56*i) for i in range(5)]
def w(a):
    for t,fl,o,v,p,fs,ms,al in T:
        if t==1 and v<=a<v+fs: return struct.unpack_from('>I',E,o+a-v)[0]
print('zmt35s:',[(i,'%x'%w(w(0xa7932c+60*i+28))) for i in range(34) if w(0xa7932c+60*i+28)])
