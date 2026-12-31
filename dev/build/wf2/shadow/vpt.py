"""vpt.py rec addr...: text of vertex programs of a recording"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/src','@BO3@/build/wf2/vp']; from sm import *; from vpx import decode,text; from vplib import parse_block
m=M(A[0])
for a in A[1:]:
    p=parse_block(m.u,int(a,16)); T=[text(decode(w)) for w in p[0]]; print('== vp %s, %d instructions'%(a,len(T))); print('\n'.join('%3d %s'%(i,t) for i,t in enumerate(T))); print('own constants',{'%d.%s'%(k>>2,'xyzw'[k&3]):'%.7g'%struct.unpack('>f',struct.pack('>I',v))[0] for k,v in p[1].items()})
