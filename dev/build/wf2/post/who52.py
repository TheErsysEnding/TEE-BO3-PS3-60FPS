"""who52.py: all uses of the picture memories 520000 / 610000 (as texture, target or in a 2D copy) in the recorded pictures"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm
for rec in ('frame1','frame2','frame3'):
    m=pm.M(rec,None); ss=pm.starts(m); W={}; n=0; seen={}
    for a,h,v in pm.walk(m,ss[0] if isinstance(ss,(list,tuple)) else ss):
        if not isinstance(h,int) or not v: continue
        r=h&0xfffc; inc=not h&0x40000000
        for k,x in enumerate(v):
            q=r+4*k if inc else r; W[q]=x
            if q==0x1808 and x:
                n+=1
                for u in range(16):
                    if W.get(0x1a0c+32*u,0)>>31 and W.get(0x1a00+32*u) in (0x520000,0x610000,0x598000): seen.setdefault(('tex%d'%u,'%x'%W[0x1a00+32*u],'%x'%W.get(0x1a18+32*u,0),'target %x'%W.get(0x210,0),'fp %x'%W.get(0x8e4,0)),[]).append(n)
                if W.get(0x210) in (0x520000,0x610000): seen.setdefault(('target','%x'%W[0x210],'clip %x %x'%(W.get(0x200,0),W.get(0x204,0)),'fp %x'%W.get(0x8e4,0)),[]).append(n)
    print(rec,n,'draws'); [print('   ',k,v[:6],len(v)) for k,v in seen.items()]
