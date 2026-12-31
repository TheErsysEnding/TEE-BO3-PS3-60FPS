"""Shorter pixel programs (spe/fpov.c inside the game's job r_shaderpatch_ps3), live in the running measuring version:
fpospe.py load | on | off | stat [ms] | out      switch: word 2c96404 (1 on, 2 count, 3 both), shortest program in units of 16 bytes: 2c96408, counters: 2c9ee00 (programs, ticks of 79.8 MHz, units before, after)"""
import sys,struct,re,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import ldfile
AT,ST,TB,IMG=0x2c96400,0x2c9ee00,0x2c9f000,0xbe8680; B='@BO3@/build/spe/'; E=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); old=lambda a,n=4:E[a-0x10000:a-0x10000+n]
SW='w32 %x '%(AT+4); ON,OFF,CNT=SW+'1',SW+'0',SW+'3'
def blocks(mode=0,minq=40):
    b=bytearray(open(B+'fpo.bin','rb').read()); assert struct.unpack_from('>I',b)[0]==0x2b0b3; struct.pack_into('>4I',b,4,mode,minq,ST,TB); s=open(B+'stub.bin','rb').read(); assert len(s)<=0x7c and len(b)<=0x4700
    return [(ST,bytes(16)),(TB,bytes(1024)),(AT,bytes(b)),(IMG+0x5900,s),(IMG+0x470,struct.pack('>I',0x40200000)),(IMG+0xaa0,struct.pack('>I',0x33000000|((0x5900-0xaa0)>>2)<<7))]
def undo(): return [(IMG+0xaa0,old(IMG+0xaa0)),(IMG+0x470,old(IMG+0x470)),(IMG+0x5900,old(IMG+0x5900,0x68))]
if __name__=='__main__':
    assert old(IMG+0xaa0).hex()!='3309cc00'; c=A[0]; f=ftp()
    if c=='load': print(ldfile.load(f,blocks()).strip()[-60:])
    if c=='out': print(send(f,OFF,10,1).strip()[-20:]); print(ldfile.load(f,undo()).strip()[-60:])
    if c in('on','off'): print(send(f,ON if c=='on' else OFF,10,1).strip()[-40:])
    if c=='stat':
        ms=int(A[1]) if len(A)>1 else 2000; t=send(f,'w32 %x 0; w32 %x 0; w32 %x 0; w32 %x 0; %s; mark a; wait %d; mark b; %s; wait 100; r32 %x 4'%(ST,ST+4,ST+8,ST+12,CNT,ms,ON,ST),20,2); m=[(int(x),int(y)) for x,y in re.findall(r'mark [ab] n=(\d+) t=(\d+)',t)]; w=[int(x,16) for x in re.findall(r'^[0-9a-f]{8}: ([0-9a-f ]+)$',t,re.M)[-1].split()[:4]]; n=m[1][0]-m[0][0]; print('Bilder %d, je Bild: %.1f Programme, %.2f ms SPE (%.1f us je Programm), Laenge %.1f -> %.1f'%(n,w[0]/n,w[1]/79800/n,w[1]/79.8/max(1,w[0]),w[2]/max(1,w[0]),w[3]/max(1,w[0])))
    f.quit()
