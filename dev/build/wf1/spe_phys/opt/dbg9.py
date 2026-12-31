import sys; sys.path.insert(0,'..')
from spuopt import *; import ir; from lst import image
p=Prog(image('coll'),text_end=0x12b30).analyse(); path=np.fromfile('../path_coll.bin',np.uint16); rom=(0x12b30,0x13230)
s=sel.choose(p,path,maxlen=400,keep=0.35,dens=20); h,off=int(sys.argv[1],16),int(sys.argv[2]); t=[t for t in s.T if t.head==h][0]
B=ir.Build; old=(B.load,B.store,B.setr1,B.barrier,B.escape)
def load(s,i):
    b,o,w=s.addr(i,s.pc); n=old[0](s,i)
    if b==s.S and o==off: print('%x load %d: known %s private %s frame %s lvl %d'%(s.pc,o,n,s.private(b,o),s.frame_of(o),s.lvl))
    return n
def store(s,i):
    b,o,w=s.addr(i,s.pc)
    if b==s.S and o==off: print('%x store %d: value %s private %s frame %s lvl %d'%(s.pc,o,s.reg(i.rt),s.private(b,o),s.frame_of(o),s.lvl))
    return old[1](s,i)
def setr1(s,v):
    old[2](s,v); print('%x r1 = %d frames %s next %d'%(s.pc,s.lvl,s.frames,s.nframe))
def barrier(s,*a):
    k=(s.S,off); z=k in s.known; r=old[3](s,*a); 
    if z: print('%x barrier: known before %s, after %s'%(s.pc,z,k in s.known))
    return r
B.load,B.store,B.setr1,B.barrier=load,store,setr1,barrier
b=ir.build(p,t.pcs,t.endpc,t.cnt,rom); print('escaped',b.escaped)
