"""srec.py: the surface records of the game (in the job at xs[3], corner address at +34) for some draws of the far map: what else stands in them?"""
import os,sys,struct,json; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut'); import numpy as np
from cmpcut import *
P='@BO3@/build/wf2/shadow/cut/run/out/'; m,D,nw,end=run(P+'ref_24_0.bin',24); n='fire'
j=json.load(open('@BO3@/logs/snap/%s/snap.json'%n)); mm=np.memmap('@BO3@/logs/snap/%s/mem.bin'%n,np.uint8,'r'); R=[(int(a,16),l,o) for a,l,f,o in j['regions'] if int(a,16) in (0x10000,0x30000000)]
W={a:mm[o:o+l//4*4].view('>u4') for a,l,o in R}
B=[d for d in D if d[2]>=72 and d[4]>>31][::97][:14]
for d in B:
    x=d[4]; hits=[]
    for a,w in W.items():
        for v in (x,x&0x7fffffff,(x&0x7fffffff)+0x30000000):
            for i in np.flatnonzero(w==v)[:6]: hits.append((a+4*int(i),v))
    print('draw: indices %x n %d corners %08x'%(d[1]&0x7fffffff,d[2],x),'found at',['%x (%x)'%h for h in hits][:6])
    for h,v in hits[:2]:
        b=h-0x34; a=0x10000 if h<0x30000000 else 0x30000000; q=W[a][(b-a)//4:(b-a)//4+24]; print('      ',' '.join('%08x'%y for y in q))
