"""Everything the texture streaming does, for some seconds: searches, starts, ends, cancels (ring of 32 byte entries, read in one piece):  streamlog.py [seconds] [lines]"""
import sys,struct,time,re,collections,json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import cload,ldfile
from ps3 import get,T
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
 .macro SLOT
 lbz 0,24(3)
 stw 0,8(10)
 lwz 0,28(3)
 stw 0,12(10)
 lwz 0,16(3)
 stw 0,20(10)
 lwz 0,8(3)
 stw 0,24(10)
 lwz 0,0(3)
 stw 0,28(10)
 .endm
 .globl log_find
log_find: mflr 0
 stdu 1,-128(1)
 std 0,144(1)
 std 3,112(1)
 bl a4324d8
 ld 3,112(1)
 LOG 1
 SLOT
 lwz 0,36(3)
 stw 0,16(10)
 ld 0,144(1)
 addi 1,1,128
 mtlr 0
 blr
 .globl log_start
log_start: mflr 0
 stdu 1,-128(1)
 std 0,144(1)
 std 3,112(1)
 bl a433068
 std 3,120(1)
 mr 5,3
 ld 3,112(1)
 LOG 2
 SLOT
 stw 5,16(10)
 ld 3,120(1)
 ld 0,144(1)
 addi 1,1,128
 mtlr 0
 blr
 .globl log_done
log_done: LOG 3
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
 lwz 0,0(3)
 stw 0,28(10)
 b a431990
 .globl log_drop
log_drop: LOG 4
 SLOT
 mflr 0
 stw 0,16(10)
 b a430ce0
"""%(W+16,RING)
F=[(0x433828,0x4324d8,'log_find'),(0x433848,0x433068,'log_start')]+[(a,0x431990,'log_done') for a in (0x433650,0x4336b8)]+[(a,0x430ce0,'log_drop') for a in (0x430f74,0x433660,0x4336c8,0x433710,0x433218,0x433234,0x4333d4,0x4334b8)]
def rec(f,sec):
    t='@BO3@/build/leaf/streamlog.S'; open(t,'w',newline='\n').write(SRC); b,s=cload.build([t],AT,(),'streamlog')
    off=[ldfile.words(a,bl(a,o)) for a,o,_ in F]; ldfile.load(f,off); ldfile.load(f,[(W,bytes(64)),(RING,bytes(32*N)),(AT,b)]); ldfile.load(f,[ldfile.words(a,bl(a,s[n])) for a,o,n in F]); time.sleep(sec); ldfile.load(f,off)
    send(f,'dump %x %x'%(W&~0xff,RING+32*N-(W&~0xff)),30,3); time.sleep(.5); d=get(f,T+'tee_dump.bin'); n,=struct.unpack_from('>I',d,W+16-(W&~0xff)); R=[struct.unpack_from('>8I',d,RING-(W&~0xff)+32*i) for i in range(N)]; k=n%N; return n,((R[k:]+R[:k]) if n>N else R[:n])
if __name__=='__main__':
    f=ftp(); n,E=rec(f,float(A[0]) if A else 2); f.quit(); print(n,'Eintraege'); t0=E[0][0] if E else 0
    fl=lambda x: struct.unpack('>f',struct.pack('>I',x))[0]
    for e in E[:int(A[1]) if len(A)>1 else 40]:
        s='%8.2f ms Platz %d Typ %d Textur %6d '%(((e[0]-t0)&0xffffffff)/79800,e[7],e[2],e[3])
        print(s+{1:'SUCHE   Rang %.0f Zustand %d'%(fl(e[4]),e[6]),2:'START   Ergebnis %d Zustand %d Flags %08x'%(e[4],e[6],e[5]),3:'FERTIG  Speicher %08x Flags %08x Paket %d'%(e[4],e[5],e[6]),4:'ABBRUCH von %x Zustand %d Flags %08x'%(e[4],e[6],e[5])}[e[1]])
    print('Arten',collections.Counter((e[1],e[2],e[3]) for e in E).most_common(12)); print('Dauer %.2f s'%(((E[-1][0]-t0)&0xffffffff)/79.8e6 if E else 0))
