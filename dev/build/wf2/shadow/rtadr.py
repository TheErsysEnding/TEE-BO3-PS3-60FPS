"""rtadr.py: texture descriptors (format, size, pitch, offset) in the main memory of r20 that lie in the first 64 MB of the chip memory: which picture memory lies where"""
from view import *; import collections
C=collections.OrderedDict()
for b,l,o in REG[:4]:
    if o%4: q=np.frombuffer(bytes(mm[o:o+l//4*4]),'>u4')
    else: q=np.frombuffer(mm,'>u4',l//4,o)
    # CellGcmTexture: [fmt mip dim cube][remap][w h][depth loc pad][pitch][offset]
    f=q[:-5]; w=q[2:-3]>>16; h=q[2:-3]&0xffff; p=q[4:-1]; of=q[5:]; loc=q[3:-2]
    ok=((f>>24&0x1f)|0x80>=0x81)&(f>>24>=0x81)&(f>>24<0xe0)&((f>>16&255)>=1)&((f>>16&255)<=13)&((f>>8&255)>=1)&((f>>8&255)<=3)&(w>0)&(w<=4096)&(h>0)&(h<=4096)&(p<=16384)&(p>0)&(of<0x2f40000)&((loc>>8&255)<=1)&((loc>>16)>=1)&((loc>>16)<=2)
    for i in np.flatnonzero(ok): k=(int(of[i]),int(w[i]),int(h[i]),int(p[i]),'%02x'%(int(f[i])>>24),int(loc[i])>>8&255); C.setdefault(k,[]).append(b+4*int(i))
for k in sorted(C): print('%08x..%08x %4dx%-4d pitch %5d fmt %s loc %d  at %s'%(k[0],k[0]+k[3]*k[2],k[1],k[2],k[3],k[4],k[5],' '.join('%x'%a for a in C[k][:4])))
