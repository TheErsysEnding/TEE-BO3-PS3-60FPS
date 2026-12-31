import struct,collections
d=open('@BO3@/build/wf2/shadow/cut/run/ls.bin','rb').read(); T=collections.Counter(); N=collections.Counter(); L=[]
for o in range(0x3ae00,0x3ae00+0x900,8):
    a,r=struct.unpack_from('>2I',d,o)
    if not 0x80000000<=a<0x8a000000 or not 1<=r>>16<=5: break
    T[r>>16]+=1; N[r>>16]+=r&0xffff; L.append((r&0xffff,r>>16,'%x'%(a+0xb0000000)))
L.sort(reverse=True); print({1:'no time',2:'set full',3:'keeps the own list',4:'form',5:'moves'}); print(dict(T),dict(N)); print(L[:40])
