"""What becomes of the loads: every end of a load (431990) and every cancel (430ce0 callers) into a ring:  donelog.py [seconds]"""
import sys,struct,time,re,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import cload,ldfile
AT,W,RING,N=0xdce000,0x2c98900,0x2c9a000,512
SRC=""" .text
 .set CNT,%#x
 .set RING,%#x
 .globl _start
_start:
 .macro LOG kind
 lis 11,CNT@ha
 addi 11,11,CNT@l
 lwz 9,0(11)
 addi 8,9,1
 stw 8,0(11)
 rlwinm 9,9,5,18,26
 lis 10,RING@ha
 addi 10,10,RING@l
 add 10,10,9
 mftb 0
 stw 0,0(10)
 li 0,\\kind
 stw 0,4(10)
 .endm
 .globl log_done
log_done: LOG 1
 lbz 0,0(4)
 stw 0,8(10)
 lwz 0,4(4)
 stw 0,12(10)
 lwz 0,28(4)
 stw 0,16(10)
 lwz 0,16(3)
 stw 0,20(10)
 lwz 0,20(3)
 stw 0,24(10)
 lwz 0,8(4)
 stw 0,28(10)
 b a431990
 .globl log_drop
log_drop: LOG 2
 lbz 0,24(3)
 stw 0,8(10)
 lwz 0,28(3)
 stw 0,12(10)
 lwz 0,52(3)
 stw 0,16(10)
 lwz 0,16(3)
 stw 0,20(10)
 lwz 0,8(3)
 stw 0,24(10)
 mflr 0
 stw 0,28(10)
 b a430ce0
"""%(W+16,RING)
t='@BO3@/build/leaf/donelog.S'; open(t,'w',newline='\n').write(SRC); b,s=cload.build([t],AT,(),'donelog')
F=[(a,0x431990,'log_done') for a in (0x433650,0x4336b8)]+[(a,0x430ce0,'log_drop') for a in (0x433660,0x4336c8,0x433710,0x433218,0x433234,0x4333d4,0x4334b8)]
def rd(f,a,n):
    o=[]
    while n: k=min(n,256); t=send(f,'r32 %x %d'%(a,k),20,2); o+=[int(x,16) for m in re.finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',t,re.M) for x in m[1].split()]; a+=4*k; n-=k
    return o
f=ftp(); off=[ldfile.words(a,bl(a,o)) for a,o,_ in F]; ldfile.load(f,off); ldfile.load(f,[(W,bytes(64)),(RING,bytes(32*N)),(AT,b)]); ldfile.load(f,[ldfile.words(a,bl(a,s[n])) for a,o,n in F])
time.sleep(float(A[0]) if A else 3); ldfile.load(f,off); n=rd(f,W+16,1)[0]; k=min(n,N,256); R=rd(f,RING,8*k); f.quit(); print(n,'Eintraege')
t0=R[0]
for i in range(min(k,36)): e=R[8*i:8*i+8]; print('%8.2f ms %s'%(((e[0]-t0)&0xffffffff)/79800,('fertig  Typ %d Textur %6d  Speicher %08x  abgebrochen/Flags %08x  Teile im Paket %d  Kopf %08x' if e[1]==1 else 'ABBRUCH Typ %d Textur %6d  Puffer %08x  abgebrochen/Flags %08x  Zustand %d  Aufrufer %x')%tuple(e[2:8])))
