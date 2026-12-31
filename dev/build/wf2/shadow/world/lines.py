"""lines.py names rounds: how scattered are the corners that the chip fetches? Per step: transforms (queue of 22) and memory lines of 32 / 64 / 128 bytes that hold them (a line counts again when it is not among the last 8),
the same with the corners that are really needed packed one behind the other in the order of their first use (own corner array per list, corners of the same position merged)"""
import sys, collections; NM_=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow/world','@BO3@/build/wf2/mem']; from cmpcut import *; from vcache import fifo; from feat import chain
P='@BO3@/build/wf2/shadow/world/run/out/'
@nb.njit(cache=True)
def miss(I,n):
    """the corners that are transformed, in order (queue of n)"""
    q=np.full(n,-1,np.int64); k=0; O=np.empty(len(I),np.int64); c=0
    for v in I:
        h=False
        for j in range(n):
            if q[j]==v: h=True; break
        if not h: q[k]=v; k=(k+1)%n; O[c]=v; c+=1
    return O[:c]
def pos(d,m): u=np.unique(d[3]); return u,np.frombuffer(m.rd(0x30000000+(d[4]&0x7fffffff)+8*(int(u.min())+d[8]),8*int(u.max()-u.min()+1)),'>u8')[u-u.min()]
if __name__=='__main__':
    for t0,ts in (('step 8',(23,24)),('step 9',(25,26,27,28))):
        for nm,ro in zip(NM_[0].split(','),NM_[1].split(',')):
            S=collections.Counter(); H=collections.Counter()
            for t in ts:
                m,D,nw,end=run(P+'%s_%d_%s.bin'%(nm,t,ro),t)
                for d in D:
                    I=d[3]
                    if I is None or len(I)%3: continue
                    S['draws']+=1; S['tri']+=len(I)//3; S['idx']+=len(I); a0=(d[4]&0x7fffffff)+8*d[8]; M=miss(I,22); S['T']+=len(M); S['span']+=int(I.max()-I.min()+1); u,p=pos(d,m); S['uniq']+=len(u)
                    for L in (32,64,128): S['f%d'%L]+=fifo((a0+8*M)//L,8); S['u%d'%L]+=len(np.unique((a0+8*u)//L))
                    c=np.searchsorted(u,I); _,first,inv=np.unique(p,return_index=True,return_inverse=True); w=first[inv][c]; x=w.reshape(-1,3)[chain(w,len(u))].reshape(-1); M=miss(x,22); S['T2']+=len(M); _,f,iv=np.unique(x,return_index=True,return_inverse=True); r=np.argsort(np.argsort(f)); x=r[iv]; M=miss(x,22); S['uniq2']+=len(f)
                    for L in (32,64,128): S['g%d'%L]+=fifo(8*M//L,8)
            q=S; print('%s %-10s draws %d tri %d: transforms %d, different corners %d (span %d) | lines fetched 32 B %d (%.2f per transform), 64 B %d (%.2f), 128 B %d (%.2f)\n%21s packed + merged + chained: transforms %d, different corners %d (%d KB), lines 32 B %d, 64 B %d, 128 B %d'%(t0,nm,q['draws'],q['tri'],q['T'],q['uniq'],q['span'],q['f32'],q['f32']/q['T'],q['f64'],q['f64']/q['T'],q['f128'],q['f128']/q['T'],'',q['T2'],q['uniq2'],8*q['uniq2']>>10,q['g32'],q['g64'],q['g128']))
