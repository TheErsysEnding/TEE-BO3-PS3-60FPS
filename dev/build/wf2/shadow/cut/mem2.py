"""mem2.py: which parts of the main memory of the chip change between the recordings (blocks of 64 KB, 30000000..39f00000)"""
import os,sys; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import numpy as np, json
S={}
for n in ('r20','fire'):
    j=json.load(open('@BO3@/logs/snap/%s/snap.json'%n)); mm=np.memmap('@BO3@/logs/snap/%s/mem.bin'%n,np.uint8,'r'); a,l,f,o=[x for x in j['regions'] if int(x[0],16)==0x30000000][0]; S[n]=mm[o:o+l]
for n in ('frame1','frame2','frame3'): S[n]=np.memmap('@BO3@/logs/snap/%s/frame.cmd'%n,np.uint8,'r')[64:64+0x9f00000]
B=1<<16; N=0x9f00000//B
def runs(m):
    R=[]; 
    for i,x in enumerate(m):
        if R and R[-1][2]==x: R[-1][1]=i+1
        else: R.append([i,i+1,x])
    return R
for a,b in (('r20','fire'),('fire','frame1'),('frame1','frame2'),('frame2','frame3')):
    m=[bool((S[a][i*B:i*B+B]==S[b][i*B:i*B+B]).all()) for i in range(N)]; print(a,b,'equal blocks %d of %d'%(sum(m),N)); print('   different:',' '.join('%x..%x'%(0x30000000+x*B,0x30000000+y*B) for x,y,e in runs(m) if not e)[:900])
