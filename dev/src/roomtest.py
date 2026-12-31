"""room search of the sound, live in the running game (measuring version of the finished build):  roomtest.py build | test [seconds] | on | off | ab [rounds]"""
import sys,struct,time; sys.path.insert(0,'@BO3@/src')
from abw import *; import cload,ldfile
AT,WORK=0xdcd000,0x2c98800; P='@BO3@/src/patch/'; F0=0x5f4288; OLD=0xf821fef1
br=lambda a,t:0x48000000|(t-a)&0x3fffffc
GLUE=""" .text
 .globl _start
_start: b snd_room
 .globl .o_room
.o_room: stdu 1,-272(1)
 b a5f428c
 .globl .n_room
.n_room: b snd_room
"""
def make():
    g='@BO3@/build/leaf/roomglue.S'; open(g,'w',newline='\n').write(GLUE)
    return cload.build([g,P+'room.S',P+'roomtest.c'],AT,('WORK=%#x'%WORK,),'room')
def rd(f,a,n):
    t=send(f,'r32 %x %d'%(a,n),20,2); return [int(x,16) for m in __import__('re').finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',t,__import__('re').M) for x in m[1].split()]
if __name__=='__main__':
    c=sys.argv[1]; A=[int(x) for x in sys.argv[2:]]; b,s=make(); T,N=s.get('.t_room',s.get('t_room')),s['snd_room']; print(len(b),hex(T),hex(N))
    if c=='build': sys.exit(0)
    f=ftp(); off=ldfile.words(F0,OLD)
    if c=='test':
        ldfile.load(f,[off]); ldfile.load(f,[(WORK,bytes(128)),(AT,b)]); print(ldfile.load(f,[ldfile.words(F0,br(F0,T))]).strip()[-50:]); time.sleep(A[0] if A else 20); w=rd(f,WORK,28); ldfile.load(f,[off])
        print('gerechnet %d, falsch %d, ohne Raum %d, Karten je Aufruf %s, mit Knoten %d, Teile je Aufruf %.1f'%(w[0],w[1],w[2],w[3:11],w[11],w[12]/max(1,w[0]))); print('Beispiel',['%08x'%x for x in w[15:20]]); print('Zeit je Aufruf: Original %.2f us, neu %.2f us'%(w[21]/79.8/max(1,w[0]),w[22]/79.8/max(1,w[0])))
    if c=='on': ldfile.load(f,[off]); ldfile.load(f,[(AT,b)]); print(ldfile.load(f,[ldfile.words(F0,br(F0,N))]).strip()[-50:])
    if c=='off': print(ldfile.load(f,[off]).strip()[-50:])
    if c=='ab': abw(f,[('ohne','code %x %08x'%(F0,OLD)),('neue Raumsuche','code %x %08x'%(F0,br(F0,N)))],A[0] if A else 24)
    f.quit()
