"""cmpfx.py snapshot: compares what the original and the changed job fx_draw write: surfaces (triangles, first index, constants, marks) in the order of their keys"""
import sys, struct, subprocess, collections
sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
s=sys.argv[1]; S=Snap(s); FE=S.u32(0xe0be58); D={}
for v in ('old','new'):
    b=subprocess.run(['wsl','-e','cat','/tmp/fxjob/%s_%s.out'%(v,s)],stdin=subprocess.DEVNULL,capture_output=True).stdout; P=[]; o=0
    while o<len(b): a,n=struct.unpack_from('>2I',b,o); P.append((a,b[o+8:o+8+n])); o+=8+n
    D[v]=P; print(v,len(P),'writes',sum(len(d) for a,d in P),'bytes')
def surf(P):
    T={}; K=[]
    for a,d in P:
        if FE+0x40000<=a<FE+0x44000 and len(d)==16: T[(a-FE-0x40000)//16]=d
        if len(d)==8: 
            k=struct.unpack('>Q',d)[0]; K.append((a,k))
    return T,K
R={}
for v in D:
    T,K=surf(D[v]); K=[(a,k) for a,k in K if (k&0xffff) in T]; R[v]=(T,K); print(v,'surfaces',len(T),'keys of surfaces',len(K),'range of the list %x..%x'%(min(a for a,k in K),max(a for a,k in K)) if K else '')
def seq(v):
    """runs of surfaces with the same upper key bits, sorted by the key as the game does"""
    T,K=R[v]; o=[]
    for a,k in sorted(K,key=lambda x:x[1]):
        t,i,ao,ac=struct.unpack('>IIHH',T[k&0xffff][:12]); o.append((k>>16,i,t,ao if ac else 0,ac,T[k&0xffff][12:]))
    return o
A,B=seq('old'),seq('new')
def join(o):
    r=[]
    for k,i,t,ao,ac,m in o:
        if r and r[-1][0]==k and r[-1][4]==0 and ac==0 and r[-1][1]+6*r[-1][2]==i: r[-1][2]+=t
        else: r.append([k,i,t,ao,ac])
    return r
print('draws after joining surfaces that follow each other: old %d new %d, the same: %s'%(len(join(A)),len(join(B)),join(A)==join(B)))
print('surfaces old',len(A),'new',len(B)); C=collections.Counter((m[3]&0x16)==0x10 and 'one' or 'two' for *_,m in B); print(C,collections.Counter('hard' if m[3]&0x20 else 'soft' for *_,m in B),'marks',collections.Counter(m.hex() for *_,m in B))
