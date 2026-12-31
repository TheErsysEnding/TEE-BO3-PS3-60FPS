"""down8.py: code of the game around the first two draws of the post-processing, the arguments of the draw function there, and what is written between them besides the command list"""
from t_cube import *
import subprocess
lst=lambda a,n:[print('%x: %08x'%(a+4*i,m.r32(a+4*i))) for i in range(n)]
print('words behind the calls', ['%x %08x'%(a,m.r32(a)) for a in (0x3d5218,0x3d521c,0x3d52a8,0x3d52ac,0x3d5338,0x3d533c)])
log=[]
def pre(mm):
    r=mm.regs.r; log.append([hex(r[i]&0xffffffff) for i in range(3,11)]); return None
import inspect; print(inspect.signature(m.hook)); print((m.hook.__doc__ or '')[:600])
for a in range(0x1987200,0x1987290,4):
    p=m.r32(a)
    if p and m.mapped(p):
        try:
            nm=m.read(m.r32(p),60).split(b'\0')[0]; q=m.r32(m.r32(p+24)+20); e=m.r32(q+16) if q else 0; print('%x -> %x %s'%(a,p,nm.decode('latin1')), 'head %x place %x units %d'%(m.r32(e+4),m.r32(e+8),(m.r32(e+12)>>16)+1) if e else '')
        except Exception as x: print('%x -> %x'%(a,p),'?',str(x)[:60])
