"""FOR THE LEADING SESSION (talks to the console, about 40 s): does the ONE pass (part down) write exactly the same small picture as the game's two passes?   downchk.py rounds "name=commands" ...
   cd @BO3@/src ; python freeze.py 0 && python ../build/wf2/post/down/downchk.py 2 ; python freeze.py off
The small picture (610000, 320 x 180) is written over in every picture from row 0 to 89 by a later pass, but its rows 90 to 95 stay as the second copy has left them (nobody else writes there): 6 rows x 320 pixels, result of the real chip.
Prints for every pair of states how many of the 5,760 colour values differ and by how much; the pair of a state with itself shows what moves on its own (must be 0 in the frozen scene).  downchk.py test = without the console (made-up console)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys, re, time; ARG=sys.argv[1:]; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']; sys.stdout.reconfigure(encoding='utf8',errors='replace',line_buffering=True)
import numpy as np
A0,N0=0xc0610000+90*0xa00,6*0xa00; W=0x2c9ea40
def rows(f):
    a=send(f,'snap %x %x'%(A0,N0),20,1.5,1); assert 'snap ok' in a,a[-200:]; time.sleep(1); d=get(f,T+'tee_dump.bin'); return np.frombuffer(d[-N0:],np.uint8).reshape(6,640,4)[:,:320].astype(int)
def main(N,V):
    f=ftp(); P={}
    try:
        for r in range(N):
            for n,c in V: a=send(f,c+'; wait 500; r32 %x 10'%W,20,1.5,1); P[n,r]=rows(f); print(n,r,'counters (word, done, left, why, installed, unknown):',' '.join((re.findall(r'%08x:((?: [0-9a-f]{8})+)'%W,a) or ['?'])[0].split()[:6])); time.sleep(.9)
    finally: print(send(f,V[-1][1]+'; wait 300',15,1.5).strip()[-60:]); f.quit()
    K=list(P)
    for i,x in enumerate(K):
        for y in K[i+1:]:
            d=np.abs(P[x]-P[y]); print('%-8s / %-8s values that differ: colours %5d of 5760, alpha %4d of 1920, largest %d'%('%s %d'%x,'%s %d'%y,int((d[...,1:]>0).sum()),int((d[...,0]>0).sum()),int(d.max())))
if __name__=='__main__':
    if ARG[:1]==['test']:
        import pm_fake as F; send,ftp,get,T=F.send,F.ftp,F.get,F.T
    else: from remote import send; from ps3 import ftp, get, T
    V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ')) for a in ARG[1:]] or [('alt','w32 2c9ea40 1'),('neu','w32 2c9ea40 0'),('vier','w32 2c9ea40 2')]; main(int(ARG[0]) if ARG and ARG[0].isdigit() else 2,V)
