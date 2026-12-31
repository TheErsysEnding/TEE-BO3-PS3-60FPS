"""Gives the player a weapon in the running offline game with the functions of the game itself:  give.py [name]   (minigun = Death Machine)"""
import sys,re,time; sys.path.insert(0,'@BO3@/src')
from remote import send,picture; from ps3 import *; import cload,ldfile
AT,NAME=ldfile.CODE['give'][0],ldfile.AREA['give'][0]
SRC=""" .text
 .globl _start
_start:
 .globl give
give: mflr 0
 stdu 1,-176(1)
 std 0,192(1)
 std 31,160(1)
 std 30,152(1)
 std 29,144(1)
 lis 4,%#x
 ori 4,4,%#x
 addi 3,1,112
 bl a780960
 lwz 31,112(1)
 cmpwi 31,0
 beq 9f
 lis 30,0x17b
 ori 30,30,0xb2e8
 lwz 29,468(30)
 mr 3,30
 mr 4,29
 mr 5,31
 li 6,0
 lis 7,0x261
 lwz 7,0x65f0(7)
 bl a3afc08
 mr 3,30
 mr 4,31
 li 5,0
 bl a2f1ec8
 li 3,0
 mr 4,31
 bl a3b0ac4
9: mr 3,31
 ld 31,160(1)
 ld 30,152(1)
 ld 29,144(1)
 ld 0,192(1)
 addi 1,1,176
 mtlr 0
 blr
"""%(NAME>>16,NAME&0xffff)
def load(f,name):
    t='@BO3@/build/leaf/give.S'; open(t,'w',newline='\n').write(SRC); b,s=cload.build([t],AT,(),'give'); ldfile.load(f,[(NAME,name.encode()+bytes(32-len(name))),(AT,b)]); return s['give']
if __name__=='__main__':
    n=sys.argv[1] if len(sys.argv)>1 else 'minigun'; f=ftp(); a=load(f,n); print(send(f,'where; scall %x; wait 1500; shot; where'%a,20,3).strip()[-420:]); print(picture(f,'waffe')); f.quit()
