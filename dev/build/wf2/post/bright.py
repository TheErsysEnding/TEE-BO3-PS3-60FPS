"""bright.py: the program of the bright pass / the combining pass: as the game has it, after the shortener of the running build, and in the model of the chip"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl','@BO3@/build/wf2/post/dz','@BO3@/build/wf2/post']
from exq import *; from lib import *; import pm
from pics import finish
HD=bytes.fromhex('0f020405ef03005900efff1100000100')
def length(b):
    n=0
    while 1:
        w=[x>>16|(x&0xffff)<<16 for x in struct.unpack('>4I',b[n:n+16])]; n+=16
        if any((v&3)==2 for v in w[1:4]): n+=16
        if w[0]&1: return n
def get(rec,k):
    m=pm.M(rec,None); L=[]
    for a in k: b=m.rd(0xc0000000+a,2048); L.append((b[:length(b)],8))
    return L
def finish40(L,ctl=0x8000440):
    """like pics.finish, with the control word of these passes (R0 = result)"""
    with open(HERE+'x/br0.blob','wb') as f:
        f.write(struct.pack('>I',len(L)))
        for i,(p,r) in enumerate(L): f.write(struct.pack('>4I',i,ctl,len(p)//16,1)+p)
    r=wsl('sh @BO3_WSL@/build/wf2/post/dz/run.sh short x/br0.blob x/br1.blob'); O=unblob('x/br1.blob'); assert len(O)==len(L),r; return O
if __name__=='__main__':
    L=get('frame1',[0xe3fc200,0xe3fb780,0xe3f9e80])+get('frame2',[0xdff1780])
    O=finish40(L)
    for n,(p,r),(q,s) in zip(('bright f1','combine f1','cube f1','bright f2'),L,O): print('=====',n,len(p)//16,'->',len(q)//16,'units, registers',s); a=passes(p,r); b=passes(q,s); print('model cycles',a[1],'->',b[1], b[2][-300:] if b[1] is None else ''); print('\n'.join('   '+x for x in fx.text(q)) if n!='cube f1' else '')
