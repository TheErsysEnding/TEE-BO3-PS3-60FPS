"""near2.py: who computes 63/64 * near : code that loads the numbers 0.984375 / 0.015625 near each other; EBOOT file offsets -> addresses"""
import struct, re
E=open('@BO3@/input/EBOOT.elf','rb').read()
n=struct.unpack_from('>H',E,56)[0]; po=struct.unpack_from('>Q',E,32)[0]; PH=[]
for i in range(n):
    t,f,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',E,po+56*i); PH.append((t,f,off,va,fs,ms)); print('%x fl %x off %x va %x fsz %x msz %x'%PH[-1])
def va(o):
    for t,f,off,v,fs,ms in PH:
        if t==1 and off<=o<off+fs: return v+o-off
for v in (63/64.,.984375,1/640.,64.,1/63.,64/63.,63.,.1):
    p=struct.pack('>f',v); i=E.find(p); L=[]
    while i>=0 and len(L)<30:
        if i%4==0 and va(i): L.append('%x'%va(i))
        i=E.find(p,i+1)
    print(v,L)
