"""vpof.py rec fpword: vertex programs used together with this pixel program, as text, and the constants they read"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/src','@BO3@/build/wf2/vp']; from sm import *; from vpx import decode,text; from vplib import parse_block; import collections, re
m=M(A[0]); w=int(A[1],16); C=collections.Counter(); K={}
for o in draws(m,(15,16,17,22,31)):
    if isinstance(o,tuple) or not o.prim or o.G.get(0x8e4)!=w: continue
    C[o.vp]+=1; K.setdefault(o.vp,o)
print([('%x'%k,v) for k,v in C.items()])
for vp in list(C)[:int(A[2]) if len(A)>2 else 1]:
    p=parse_block(m.u,vp); T=[text(decode(w)) for w in p[0]]; print('== vp %x, %d instructions'%(vp,len(T))); print('\n'.join('%3d %s'%(i,t) for i,t in enumerate(T))); print('own constants',{'%d.%s'%(k>>2,'xyzw'[k&3]):'%.7g'%struct.unpack('>f',struct.pack('>I',v))[0] for k,v in p[1].items()})
    c=np.frombuffer(K[vp].C.astype('>u4').tobytes(),'>f4').reshape(512,4)
    for i in sorted(set(int(x) for x in re.findall(r'c\[?(\d+)\]?','\n'.join(T)))): print('c%d'%i,[float('%.7g'%x) for x in c[i]])
