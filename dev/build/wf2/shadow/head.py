"""head.py name list [n]: first and last commands of a list written by the SPE job on the PC"""
import sys; A=sys.argv[1:]; from cmprun import *
m=Mem('@BO3@/build/wf2/shadow/run/%s%s.bin'%(A[0],A[1])); t=int(A[1]); n=int(A[2]) if len(A)>2 else 40; start=V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t+8); O=[]
for a,me,V in walk(m,start): O.append((a,me,V))
f=lambda x:'%x %s %s'%(x[0],x[1] if isinstance(x[1],str) else '%05x'%x[1],' '.join('%x'%v for v in x[2][:18]))
print('list',t,'start %x'%start,'chunk start words',[hex(V_.w(V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t)+4*i)) for i in range(10)],'after',[hex(m.u(V_.w(V_.w(0xe0be58)+0xda2d0+128+48*t)+4*i)) for i in range(10)]); print('\n'.join(f(x) for x in O[:n])); print('...'); print('\n'.join(f(x) for x in O[-14:])); print('puts',[(hex(a),hex(l)) for a,l in m.puts[:3]],'...',[(hex(a),hex(l)) for a,l in m.puts[-5:]])
