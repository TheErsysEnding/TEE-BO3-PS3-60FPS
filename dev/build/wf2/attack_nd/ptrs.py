"""ptrs.py snap addr...: who holds this pointer in the main memory below 2d00000 (data segment) and in the heap"""
import sys, numpy as np; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
S=Snap(sys.argv[1]); 
def find(v,lim=40):
    out=[]; k=int(v).to_bytes(4,'big')
    for b,l,m,o in S.R:
        a=np.frombuffer(m,np.uint8)[o:o+(l&~3)].view('>u4') if 0 else m[o:o+(l&~3)]
        w=np.frombuffer(a,dtype='>u4') if a.flags['C_CONTIGUOUS'] else a
        i=np.flatnonzero(w==v); out+=[b+4*int(x) for x in i[:lim]]
    return out
if __name__=='__main__':
    for v in sys.argv[2:]: print(v,['%x'%x for x in find(int(v,16))])
