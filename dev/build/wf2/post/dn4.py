"""dn4.py: the 4-tap passes (draws 4 and 5) and the blur passes: state of the texture unit, program, vertex constants, vertices, as the game writes them (snapshot r20c); measured cost per pixel"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from t_glow import *
import fpdis
B,nb=lists(); B,nb=lists(); D,R=play(B); ms=[.2226,.0440,.0329,.0840,.1357,.0278,.0085,.0090,.0174,.0268,.0277,.0885,.7525,1.1477,.5686]
for i,(r,q) in enumerate(D):
    w=r.get(0x200,0)>>16; h=r.get(0x204,0)>>16; g=lambda k: r.get(k,0) if not isinstance(r.get(k,0),tuple) else 0; px=w*h or 1
    print('draw %2d target %6x %dx%d fmt %x: %.4f ms = %.1f cycles per pixel | program %x control %x'%(i,g(0x210),w,h,g(0x208),ms[i] if i<len(ms) else 0,(ms[i] if i<len(ms) else 0)*1e-3*500e6*24/px,g(0x8e4),g(0x1d60)))
    for u in range(4):
        b=0x1a00+32*u
        if g(b+12)>>31: print('      unit %d: place %x format %x wrap %x control0 %x swizzle %x filter %x size %dx%d pitch %x'%(u,g(b),g(b+4),g(b+8),g(b+12),g(b+16),g(b+20),g(b+24)>>16,g(b+24)&0xffff,g(0x1840+4*u)&0xfffff))
    if i in (4,5,6,7,9,10):
        p=g(0x8e4)&~3; b=pm.M('frame1',None).rd(0xc0000000+p,1024); O,K_,Q=fpdis.dec(b,1024); print('      '+'\n      '.join(str(x) for x in O))
        f=lambda x: struct.unpack('>f',struct.pack('>I',x))[0]
        print('      constants',{k[1]:['%.6g'%f(x) for x in v] for k,v in r.items() if isinstance(k,tuple) and k[0]=='const' and k[1]<0x1d4 and any(v)})
        print('      triangle',['%.5g'%f(x) for h_,v in q for x in v if h_&0x3ffff!=0x1808])
m.close()
