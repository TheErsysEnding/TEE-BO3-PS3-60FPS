"""allab.py [rounds] [elf] [part,part]: all new parts of the built-in version off / on, changed every 1.5 s in the running scene"""
import sys,struct,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *
N=open(A[1] if len(A)>1 else '@BO3@/build/patch/zm_all7.elf','rb').read(0xe00000); O=open('@BO3@/input/EBOOT.elf','rb').read(0xe00000)
W=lambda b,a:struct.unpack_from('>I',b,a-0x10000)[0]
PRE=[int(x,16) for x in re.findall(r"\((0x[0-9a-f]+), 0x[0-9a-f]+, 'l_",open('@BO3@/src/patch/mkpatch.py',encoding='utf8').read())]
P={'pre':PRE,'light':[0x3d3414],'cull':[0x985658,0x985580],'poly':[0x3ebd38]}
def words(b,parts): return '; '.join('code %x %x'%(a,W(b,a)) for p in parts for a in P[p])
def state(on,parts): return '; '.join(x for x in ([words(N if on else O,[p for p in parts if p in P])] if [p for p in parts if p in P] else [])+(['w32 2c91300 %d'%(0 if on else 1)] if 'pred' in parts else []))
if __name__=='__main__':
    parts=A[2].split(',') if len(A)>2 else ['pred','light','cull','poly','pre']
    f=ftp(); abw(f,[('aus: '+','.join(parts),state(0,parts)),('an',state(1,parts))],int(A[0]) if A else 24); send(f,state(1,parts),20,2); f.quit()
