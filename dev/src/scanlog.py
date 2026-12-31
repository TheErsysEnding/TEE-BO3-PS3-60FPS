"""Which textures does the game look for and what becomes of them? Writes every search and every start into a ring for some seconds:  scanlog.py [seconds]"""
import sys,struct,time,re,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import cload,ldfile
AT,W,RING,N=0xdce000,0x2c98900,0x2c9a000,1024
SRC=""" .text
 .set CNT,%#x
 .set RING,%#x
 .globl _start
_start:
 .globl log_scan
log_scan: mflr 0
 stdu 1,-128(1)
 std 0,144(1)
 std 3,112(1)
 bl a4324d8
 ld 3,112(1)
 li 5,0
 b 1f
 .globl log_start
log_start: mflr 0
 stdu 1,-128(1)
 std 0,144(1)
 std 3,112(1)
 bl a433068
 std 3,120(1)
 slwi 5,3,1
 ld 3,112(1)
 addi 5,5,1
1: lis 11,CNT@ha
 addi 11,11,CNT@l
 lwz 9,0(11)
 addi 8,9,1
 stw 8,0(11)
 rlwinm 9,9,4,18,27
 lis 10,RING@ha
 addi 10,10,RING@l
 add 10,10,9
 mftb 0
 stw 0,0(10)
 lbz 6,24(3)
 lwz 7,28(3)
 slwi 6,6,24
 or 6,6,7
 stw 6,4(10)
 lwz 7,36(3)
 stw 7,8(10)
 lwz 7,8(3)
 slwi 7,7,8
 or 7,7,5
 lhz 6,3098(3)
 slwi 6,6,16
 or 7,7,6
 stw 7,12(10)
 cmpwi 5,0
 beq 2f
 ld 3,120(1)
2: ld 0,144(1)
 addi 1,1,128
 mtlr 0
 blr
"""%(W+16,RING)
t='@BO3@/build/leaf/scanlog.S'; open(t,'w',newline='\n').write(SRC); b,s=cload.build([t],AT,(),'scanlog')
F=[(0x433828,0x4324d8,'log_scan'),(0x433848,0x433068,'log_start')]
def rd(f,a,n):
    o=[]
    while n: k=min(n,256); t=send(f,'r32 %x %d'%(a,k),20,2); o+=[int(x,16) for m in re.finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',t,re.M) for x in m[1].split()]; a+=4*k; n-=k
    return o
f=ftp(); off=[ldfile.words(a,bl(a,o)) for a,o,_ in F]; ldfile.load(f,off); ldfile.load(f,[(W,bytes(64)),(RING,bytes(16*N)),(AT,b)]); ldfile.load(f,[ldfile.words(a,bl(a,s[n])) for a,o,n in F])
time.sleep(float(A[0]) if A else 6); ldfile.load(f,off); n=rd(f,W+16,1)[0]; R=rd(f,RING,4*N); f.quit()
E=[R[4*i:4*i+4] for i in range(N)]; k=n%N; E=(E[k:]+E[:k])[-min(n,N):]; print(n,'Eintraege, gespeichert',len(E))
json_=[(t,x>>24,x&0xffffff,struct.unpack('>f',struct.pack('>I',p))[0],s>>16,s>>8&255,s&255) for t,x,p,s in E]
import json; json.dump(json_,open('@BO3@/logs/scanlog.json','w',newline='\n'))
t0=json_[0][0]
for e in json_[:40]: print('%8.2f ms  %-7s Typ %d Textur %6d Rang %12.4g Teil %d Zustand %d %s'%(((e[0]-t0)&0xffffffff)/79800,'Suche' if e[6]==0 else 'Start',e[1],e[2],e[3],e[4],e[5],'' if e[6]==0 else 'Ergebnis %d'%(e[6]>>1)))
C=collections.Counter((e[1],e[2],e[6]) for e in json_); print('haeufigste (Typ, Textur, Art):',C.most_common(14)); print('Dauer %.2f s'%(((json_[-1][0]-t0)&0xffffffff)/79.8e6),'verschiedene Texturen',len(set((e[1],e[2]) for e in json_)))
