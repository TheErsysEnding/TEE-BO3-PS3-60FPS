"""xsurv.py: all XSurface records of the recording frame2: which words are always the same (free for own data)?"""
import sys, collections; sys.path[:0]=['@BO3@/build/wf2/order','@BO3@/build/wf2/shadow']; sys.argv=['x']+sys.argv[1:]
import surf; from sm import M; import numpy as np
m=M(sys.argv[1] if len(sys.argv)>1 else 'frame2'); S=surf.surfaces(m); print(len(S),'records'); W=np.array([s[1] for s in S],np.uint32); B=np.array([s[2] for s in S],np.uint32)
for i in range(28):
    c=collections.Counter(W[:,i].tolist()); f=W[:,i].astype('>u4').tobytes(); print('+%02x: %6d different, most common %s'%(4*i,len(c),['%08x x%d'%(k,v) for k,v in c.most_common(5)]))
print('buffers record (80 bytes)')
for i in range(20): c=collections.Counter(B[:,i].tolist()); print('+%02x: %6d different, %s'%(4*i,len(c),['%08x x%d'%(k,v) for k,v in c.most_common(4)]))
