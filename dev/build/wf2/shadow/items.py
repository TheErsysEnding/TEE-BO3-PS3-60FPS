"""items.py: the item lists 23..29 in r20: kinds, words; jump table of the item loop"""
from view import *; import collections
b=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); print('jump table',['%x'%(struct.unpack_from('>I',b,0xeaac+4*i)[0]-0x4000) for i in range(9)])
v=0x1b7e510; L=w(v+1904)
for t in range(23,31):
    s=L+48*t; h=[w(s+4*i) for i in range(12)]; it=h[0]; n=h[1]; a=rd(it,8*n); W=struct.unpack('>%dI'%(2*n),a); C=collections.Counter(W[2*i]>>28 for i in range(n)); print('list',t,['%x'%x for x in h],'kinds',dict(C))
    for i in list(range(min(n,6)))+list(range(max(6,n-3),n)): print('    %3d %08x %08x'%(i,W[2*i],W[2*i+1]))
