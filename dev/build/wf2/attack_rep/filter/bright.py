"""bright.py : the bright pass of the glow reads 520000 (8 bit, sRGB) at the middle of its points and writes 598000 (half float); both stand in the recording: how many bits has an sRGB read, and does the neighbour leak in (place cut a hair lower)?"""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src','@BO3@/build/wf2/mem']
import numpy as np, ir, numtest; from frame import Mem; from fx import words,IN,text; f32=np.float32
F=Mem(rec); s=np.frombuffer(b''.join(F.b(0xc0520000+y*0xa00,1280) for y in range(180)),np.uint8).reshape(180,320,4)[...,[1,2,3,0]].astype(np.float64); d=np.frombuffer(b''.join(F.b(0xc0598000+y*0xa00,2560) for y in range(180)),'>u2').reshape(180,320,4)
prog=F.b(0xcdff1780,1024); prog=prog[:words(prog)[1]]; L=ir.load(prog); T=text(prog); print(rec,len(T),'instructions'); [print('   ',x) for x in T] if 'show' in sys.argv or rec=='frame2' else 0
nz=(d[...,:3]!=0).any(2); y,x=np.nonzero(nz); print('pixels that are not zero:',len(y))
np.savez('bright_%s.npz'%rec,s=s,d=d)
