"""rec.py: where the record of a called state block lies (memory picture r20): search the contents of the block, then its address / offset"""
import sys,struct; sys.path.insert(0,'@BO3@/build/wf2/fpload'); sys.path.insert(0,'@BO3@/build/wf2/mem')
from snapmem import *
from frame import Mem
m=Mem('frame2'); s=Snap(sys.argv[1] if len(sys.argv)>1 else 'r20')
def block(q):
    r=[]
    while True:
        w=m.u(q); r.append(w)
        if w==0x20000: return r
        k=w>>18&0x7ff; r+=[m.u(q+4+4*i) for i in range(k)]; q+=4+4*k
reg=[(a,n,mm,o) for a,n,mm,o in s.R if a<0xc0000000]
def find(b,maxn=8):
    H=[]
    for a,n,mm,o in reg:
        CH=1<<24
        for q in range(0,n,CH):
            d=bytes(mm[o+q:o+min(q+CH+len(b),n)]); k=d.find(b)
            while k>=0 and len(H)<maxn: H.append(a+q+k); k=d.find(b,k+1)
    return H
for q in (0x304e77c0,0x30597210,0x300010cc):
    B=block(q); print('%x: %d words, first'%(q,len(B)),' '.join('%x'%x for x in B[:12]),'... last',' '.join('%x'%x for x in B[-12:]))
    for lo in range(0,len(B)-24,8):
        b=struct.pack('>24I',*B[lo:lo+24]); H=find(b)
        if H: break
    print('   found (words from %d)'%lo,['%x'%(h-4*lo) for h in H])
    for h in H[:3]:
        a=h-4*lo
        for name,v in (('address',a),('offset',a-m.base),('call',a-m.base|2)):
            R=find(struct.pack('>I',v),10); print('     %s %x in'%(name,v),['%x'%r for r in R])
            for r in R[:3]: print('        ',' '.join('%08x'%s.u32(r-16+4*i) if s.ok(r-16+4*i,4) else '-' for i in range(12)))
