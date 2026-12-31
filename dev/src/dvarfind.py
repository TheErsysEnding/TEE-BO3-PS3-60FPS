"""dvarfind.py name|=hash ...: finds settings (also those a map script creates) by their hashed name in the settings store of the running game, prints address of the value, type, flags, value"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import struct,time; from ps3 import *; from remote import send; from scrhash import h
LO,HI,ST=0x25a0000,0x2650000,0xa0
def pool(f):
    send(f,'dump %x %x'%(LO,HI-LO),40,1,1.5); time.sleep(1); d=get(f,T+'tee_dump.bin'); assert len(d)==HI-LO,len(d); return d
def find(d,n):
    k=int(n[1:],16) if n[0]=='=' else h(n); o=-1; R=[]
    while (o:=d.find(struct.pack('>I',k),o+1))>=0:
        if o%4==0 and (LO+o-0x25eb0f8)%ST==0: w=struct.unpack_from('>8I',d,o); R.append((LO+o+8,w[1]>>8&255,w[1],w[2]))
    return R
if __name__=='__main__':
    f=ftp(); d=pool(f); f.quit(); open('@BO3@/logs/dvarpool.bin','wb').write(d)
    for n in A:
        R=find(d,n); print('%-46s %s'%(n,'  '.join('Wert bei %08x Typ %d Flags %08x = %08x'%r for r in R) or 'nicht da'))
