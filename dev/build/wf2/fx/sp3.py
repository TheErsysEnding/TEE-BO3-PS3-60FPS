"""sp3.py rec [draws]: textures, vertex data of the effect draws of a complete recording"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *; import tx, pickle
class RG:                                    # register file as tx.py wants it
    def __init__(s,G): s.G=G
    def __getitem__(s,k):
        if isinstance(k,slice): return [s.G.get(4*i,0) for i in range(k.start,k.stop)]
        return s.G.get(4*k,0)
class MB:
    def __init__(s,m): s.m=m
    def b(s,a,n): r=s.m.arr(a,n,np.uint8); return None if r is None else r.tobytes()
if __name__=='__main__':
    m=M(A[0]); want=[int(x) for x in A[1].split(',')] if len(A)>1 else None
    for d in draws(m,[36]):
        if not d.prim or want and d.no not in want: continue
        t=tx.info(RG(d.G),0); t2=tx.info(RG(d.G),2); I=indices(d); U=np.unique(I); uv=attr(d,8,U); p=attr(d,0,U); c=attr(d,3,U); b=attr(d,9,U)
        print('%2d fpaddr %x idx %d vert %d tex0 %x fmt %02x %dx%d mips %d | mask %x fmt %02x %dx%d'%(d.no,d.G.get(0x8e4,0),len(I),len(U),t['off'],t['fmt'],t['w'],t['h'],t['mips'],t2['off'],t2['fmt'],t2['w'],t2['h']))
        if want:
            for q in range(min(len(U),12)): print('    pos',np.round(p[q],2),'uv',np.round(uv[q],3),'col',np.round(c[q],3),'t1',np.round(b[q],3))
