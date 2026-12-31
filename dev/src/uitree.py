"""uitree.py: which HUD elements does the game walk through per picture? Records their addresses in both loops (795ca8 layout, 796f7c drawing), then reads the elements. -> logs/uitree.json"""
import sys,struct,re,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import ldfile,cload
AT,BUF,LIM=0xdcfa00,0x2c99000,5900; T_='@BO3@/build/leaf/uitree.S'
SRC=''' .text
 .globl _start
_start:
 .globl rec1
rec1: lis 3,%(h)d
 ori 3,3,%(l)d
 lwz 4,0(3)
 cmplwi 4,%(m)d
 bge 1f
 addi 5,4,1
 stw 5,0(3)
 slwi 4,4,2
 add 3,3,4
 ori 5,27,1
 stw 5,4(3)
1: lwz 3,176(27)
 blr
 .globl rec2
rec2: lis 3,%(h)d
 ori 3,3,%(l)d
 lwz 4,0(3)
 cmplwi 4,%(m)d
 bge 1f
 addi 5,4,1
 stw 5,0(3)
 slwi 4,4,2
 add 3,3,4
 stw 27,4(3)
1: lhz 3,28(27)
 blr
'''%dict(h=BUF>>16,l=BUF&0xffff,m=LIM)
bl=lambda a,t:0x48000001|(t-a)&0x3fffffc
open(T_,'w',newline='\n').write(SRC); code,sym=cload.build([T_],AT,(),'uitree'); f=ftp()
a=send(f,'r32 795ca8 1; r32 796f7c 1',10,1); assert '807b00b0' in a and 'a07b001c' in a,a
ldfile.load(f,[(BUF,bytes(24576)),(AT,code)])
send(f,'code 795ca8 %08x; code 796f7c %08x; wait 400; code 795ca8 807b00b0; code 796f7c a07b001c; dump %x %x'%(bl(0x795ca8,sym['rec1']),bl(0x796f7c,sym['rec2']),BUF,24576),20,1.5); d=get(f,T+'tee_dump.bin'); n=struct.unpack('>I',d[:4])[0]; W=list(struct.unpack_from('>%dI'%n,d,4)); print(n,'Eintraege')
E=sorted({w&~1 for w in W}); print(len(E),'Elemente von %x bis %x'%(E[0],E[-1])); R=[]; s=E[0]&~0xfff; e=s
for x in E:                                                   # regions with gaps below 256 KB
    if x>e+0x40000: R.append((s,e)); s=x&~0xfff
    e=x+0x200
R.append((s,e)); print([(hex(a),hex(b-a)) for a,b in R]); M={}
for a,b in R:
    send(f,'dump %x %x'%(a,(b-a+0xfff)&~0xfff),30,1.5); M[a]=get(f,T+'tee_dump.bin')
f.quit(); D={}
for x in E:
    for a,b in R:
        if a<=x<b: D['%x'%x]=M[a][x-a:x-a+0x180].hex()
json.dump(dict(seq=W,elem=D),open('@BO3@/logs/uitree.json','w')); print(len(D),'gelesen')
