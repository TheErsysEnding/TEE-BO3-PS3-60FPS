"""passes.py [frame2] : the passes of the post-processing: target, pixel program and textures (place, format, size, filter) of every draw behind the last clear of the 3D picture"""
import sys,os,struct; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/mem']
from frame import Mem,walk,starts
F=Mem(rec); R={}; n=0; hit=0; out=[]
for a,k,v in walk(F,starts(F)[0]):
    if not isinstance(k,int): continue
    me=k&0xfffc
    for i,x in enumerate(v): R[me if k&0x10000 else me+4*i]=x
    if me==0x1808 and v[0]:
        n+=1; tx=[]
        for u in range(16):
            b=0x1a00+32*u
            if R.get(b+12,0)&0x80000000: tx.append('t%d %s%07x f%02x %dx%d p%x flt%08x wr%06x'%(u,'c' if R.get(b+4,0)&1 else 'm',R.get(b,0),R.get(b+4,0)>>8&0xff,R.get(b+24,0)>>16,R.get(b+24,0)&0xffff,R.get(0x1840+4*u,0)&0xfffff,R.get(b+20,0),R.get(b+8,0)))
        out.append((n,a,R.get(0x210,0),R.get(0x208,0),R.get(0x20c,0),R.get(0x200,0)>>16,R.get(0x204,0)>>16,R.get(0x8e4,0),tx))
small=[o for o in out if 8284<o[0]<8310 or (rec!="frame2" and o[2] in (0x9c0000,0xf80000,0x23b0000,0x598000))]
for o in small[-60:]: print('%5d %08x -> %07x fmt %08x pitch %x %dx%d prog %x | %s'%(o[0],o[1],o[2],o[3],o[4],o[5],o[6],o[7],' ; '.join(o[8][:4])))
