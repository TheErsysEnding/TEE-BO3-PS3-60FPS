import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from snap import S
import collections, numpy as np
def entries(m):
    """all surface entries of the current picture: list of (word index, kind, instances)"""
    fd=m.u(0xe0be58); used=m.u(fd+0xca614); A=m.arr(fd,used//4+64).astype(np.int64); i=0; O=[]; bad=[]
    while i<used//4:
        w=int(A[i]); s=w-(1<<32) if w>>31 else w; p=int(A[i+1])
        if w==0xfffffffe: O.append((i,'none',0)); i+=1; continue
        if -3000<s<=-16 and 0x30000000<=p<0x3a000000: O.append((i,'rigid',-16-s)); i+=9+9*(-16-s); continue
        if 0<=s<0x100000 and 0x30000000<=p<0x3a000000: O.append((i,'skin',0)); i+=9; continue
        bad.append(i); i+=1
    return fd,A,O,bad
if __name__=='__main__':
    m=S(sys.argv[1]); fd,A,O,bad=entries(m); print(collections.Counter(k for i,k,n in O),'unknown words',len(bad)); sk=[i for i,k,n in O if k=='skin']
    for i in sk[:24]: print('%6x'%(4*i),' '.join('%08x'%v for v in A[i:i+9]))
    X=np.array([A[i:i+9] for i in sk])
    for c in range(9): u=np.unique(X[:,c]); print(c,len(u),[hex(int(v)) for v in u[:14]])
