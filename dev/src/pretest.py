"""look-ahead in the object loops, live in the running game:  pretest.py load [K1 K2 KE] | on | off | ab [rounds] | single [rounds]"""
import sys,struct; sys.path.insert(0,'@BO3@/src')
from abw import *; import cload,ldfile
AT=0xdcd800; P='@BO3@/src/patch/'
HOOK=[(0x16b90c,'l_16b'),(0x37754,'l_377'),(0x10c544,'l_10c'),(0x14e524,'l_14e'),(0x116d24,'l_116'),(0xce878,'l_ce8'),(0xd86a4,'l_d86'),
 (0xd70ac,'l_d70'),(0x14ffec,'l_14f'),(0x152bf8,'l_152'),(0xe4c28,'l_e4c'),(0xe5b18,'l_e5b'),(0x16ba6c,'l_16c'),(0xe576c,'l_e57'),(0x1c8b74,'l_1c8'),(0x15364c,'l_153')]
E=open('@BO3@/build/patch/zm_all3.elf','rb').read(0xe00000)
old=lambda a:struct.unpack_from('>I',E,a-0x10000)[0]
br=lambda a,t:0x48000000|(t-a)&0x3fffffc
def make(k1=6,k2=3,ke=5,at=AT):
    s=open(P+'pre.S',encoding='utf8').read().replace('.set K1,6','.set K1,%d'%k1).replace('.set K2,3','.set K2,%d'%k2).replace('.set KE,5','.set KE,%d'%ke)
    s=s.replace(' .text\n',' .text\n.globl _start\n_start:\n',1); t='@BO3@/build/leaf/pre.S'; open(t,'w',newline='\n').write(s)
    return cload.build([t],at,(),'pre')
def words(sym,on,only=None): return '; '.join('code %x %08x'%(a,br(a,sym[n]) if on and (only is None or n in only) else old(a)) for a,n in HOOK)
if __name__=='__main__':
    f=ftp(); c=sys.argv[1]; A=[int(x) for x in sys.argv[2:]]
    if c=='load':
        b,s=make(*A); print(len(b),send(f,words(s,0),20,2).strip()[-80:]); print(ldfile.load(f,[(AT,b)]).strip()[-60:]); print(send(f,words(s,1),20,2).strip()[-60:])
    else:
        b,s=make()
        if c in('on','off'): print(send(f,words(s,c=='on'),20,2).strip()[-60:])
        if c=='ab': abw(f,[('ohne',words(s,0)),('mit Vorausladen',words(s,1))],A[0] if A else 12)
        if c=='tune':                                       # several distances at once
            V=[];
            for i,(k1,k2,ke) in enumerate([(3,2,3),(6,3,5),(10,5,6),(6,3,2)]):
                b,y=make(k1,k2,ke,AT+i*0x500); assert len(b)<=0x500; ldfile.load(f,[(AT+i*0x500,b)]); V.append(('%d %d %d'%(k1,k2,ke),words(y,1)))
            abw(f,[V[1],V[0],V[2],V[3]],A[0] if A else 16)
        if c=='single':
            for a,n in HOOK: print('%x'%a,end=' '); abw(f,[('ohne','code %x %08x'%(a,old(a))),(n,'code %x %08x'%(a,br(a,s[n])))],A[0] if A else 10)
    f.quit()
