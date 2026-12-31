"""dzs.py secs name[,name..]: finished programs of the depth buffer form (dz4gen:flr, w = 2) searched by the model: best order found, as text"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl','@BO3@/build/wf2/post/dz','@BO3@/build/wf2/post']; A=sys.argv[1:]; sys.argv=['x']
from clx import *; import pics, pickle, re
from pics import *
W={'blood':(3,'5251ee8f'),'levels':(3,'c2c177ac'),'glow':(3,'03118491'),'smoke':(2,'8075d790'),'two':(3,'eb9b80e3')}
def finished(gen='dz4gen',kind='flr',ww=2.0,names=None):
    G=importlib.import_module(gen)
    if kind: G.KIND[0]=kind
    D={}
    for n in names or W:
        k,h=W[n]; M=marks(k); H=next(x for x in M if x.startswith(h)); t,v,m,c=M[H]; w=dict(v); m=m[:2]+(ww if m[2]==1 else m[2],); p,con=G.assemble(t); w[0]=(w[0][0],)+m; q=finish([(fill(p,[(i,0,P) for i,P in con.items()],w),9)])[0]; D[n]=(q,bytes(templates()[t].head[:16]),sum(c))
    return D
if __name__=='__main__':
    import fx; F=finished(names=A[1].split(',')); D={n:(hd,1,[(0,r,q)]) for n,((q,r),hd,px) in F.items()}; r,R=search(D,float(A[0]),np=3)
    print(r[-600:]); 
    for n,L in R.items():
        L.sort(key=lambda x:x[0]); print(n,'start',[x[0] for x in L if x[1]==0][:3],'best',[(x[0],x[2]) for x in L[:5]],len(L)); print('\n'.join('   '+l for l in fx.text(L[0][3]))); pickle.dump([(x[0],x[2],x[3]) for x in L[:40]],open('@BO3@/build/wf2/post/dz/x/dzs_%s.pkl'%n,'wb'))
