"""tref.py hexaddr ...: code that makes this address (lis/addis + addi/addic/ori/load), absolute or relative to the table register r2 = df1e60"""
import sys; A=[int(x,16) for x in sys.argv[1:]]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/post')
import numpy as np
from findw import w,b,n
TOC=0xdf1e60
def tref(t,back=60,ops=(12,14,24,32,33,34,36,37,38,40,44,48,50,52,54,58,62)):
    R=[]
    for base,d in (('abs',t),('toc',t-TOC)):
        lo=d&0xffff; hi=((d+0x8000)>>16)&0xffff
        for op in ops:
            if op in (58,62): ix=np.nonzero((w>>26==op)&((w&0xfffc)==(lo&0xfffc)))[0]
            else: ix=np.nonzero((w>>26==op)&((w&0xffff)==lo))[0]
            h=(d>>16)&0xffff if op==24 else hi
            for i in ix:
                x=int(w[i]); ra=x>>16&31 if op!=24 else x>>21&31
                if base=='toc' and h==0:
                    if ra==2: R.append((b+4*int(i),op,base))
                    continue
                for j in range(int(i)-1,max(int(i)-back,0),-1):
                    y=int(w[j]); o=y>>26
                    if o in (15,) and (y>>21&31)==ra:
                        if (y>>16&31)==(0 if base=='abs' else 2) and (y&0xffff)==h: R.append((b+4*int(i),op,base))
                        break
    return R
if __name__=='__main__':
    for t in A: print('%x'%t,' '.join('%x(%d %s)'%x for x in tref(t)))
