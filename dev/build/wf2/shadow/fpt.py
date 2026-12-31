"""fpt.py rec word [...]: pixel program of the picture as text (word = register 8e4)"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/src']; from sm import *; import fpdis
m=M(A[0])
for w in A[1:]:
    w=int(w,16); a=(0xc0000000 if w&3==1 else 0x30000000)+(w&~3); b=bytes(m.arr(a,4096,'u1')); r=fpdis.dec(b); print('== %x'%w); print('\n'.join(r[0] if isinstance(r,tuple) else r))
