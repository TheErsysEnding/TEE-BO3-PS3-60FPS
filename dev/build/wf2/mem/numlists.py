"""numlists.py snap..: finds the lists of surfaces {count, numbers (16 bit), first report number} in a memory copy; how many report numbers does a picture use, and is there a limit"""
import sys, numpy as np
sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/build/wf2/mem']
from snapmem import Snap
for n in sys.argv[1:] or ['r20c']:
    S=Snap(n); H=[]
    for b,l,m,o in S.R:
        if b>=0xc0000000 or l<64: continue
        for p in range(0,l-64,0x400000):
            q=np.frombuffer(m[o+p:o+min(l,p+0x400000+4096)&~3 if 0 else o+min(l,p+0x400000)],'>u4',count=(min(l,p+0x400000)-p)//4).astype(np.int64)
            i=np.flatnonzero((q>=1)&(q<=600)); k=i+1+(q[i]+1)//2; ok=k<len(q); i,k=i[ok],k[ok]; v=q[k]; g=(v>=8192)&(v<8192+8192); i,k,v=i[g],k[g],v[g]
            # the next list follows directly and its number is this one plus the count
            for a,z,c in zip(i,k,v):
                e=z+1; cnt=int(q[a])
                if e<len(q) and 1<=q[e]<=600:
                    z2=e+1+(q[e]+1)//2
                    if z2<len(q) and q[z2]==c+cnt: H.append((b+p+4*int(a),cnt,int(c)))
    print(n,len(H),'lists that go on in turn'); 
    last=None; runs=[]
    for a,c,v in H:
        if runs and runs[-1][-1][0]<a and a-runs[-1][-1][0]<0x2000 : runs[-1].append((a,c,v))
        else: runs.append([(a,c,v)])
    for r in runs:
        if len(r)>3: print('  %x..%x: %d lists, numbers %d..%d'%(r[0][0],r[-1][0],len(r),min(x[2] for x in r),max(x[2]+x[1] for x in r)))
