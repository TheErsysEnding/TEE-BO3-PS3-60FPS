"""fin.py gen frame hash [z w]: finished program (after the shortener) of a recorded effect program with chosen marks, as text"""
from pics import *; import fpdis
def prog(G,k,h,z=None,w=None,_c={}):
    if k not in _c: _c[k]=marks(k)
    t,v,m,c=_c[k][h]; m=list(m); 
    if z is not None: m[1]=float(z)
    if w is not None: m[2]=float(w)
    p,con=G.assemble(t); x=dict(v); x[0]=(x[0][0],)+tuple(m); return fill(p,[(i,0,P) for i,P in con.items()],x),8
if __name__=='__main__':
    A=sys.argv[1:]; k=int(A[1]); Q=[]
    for q in A[2:]:
        f=q.split(','); h=[x for x in marks(k) if x.startswith(f[0])][0]; Q.append((h,f[1:]))
    G=importlib.import_module(A[0]); O=finish([prog(G,k,h,*map(float,f)) for h,f in Q],'x/fin')
    for (h,f),(p,r) in zip(Q,O):
        t,v,m,c=marks(k)[h]; print('==',h,t,f,'numbers',{G.ROLE[t][i]:tuple(round(y,4) for y in x) for i,x in v.items()},'pixels',c,'registers',r)
        L=fpdis.dec(p,3000)[0]; [print('   ',x) for x in L]
