"""mkstart.py: finished programs (after the shortener) of the dearest effect draws as start programs for fpload/search.py -> x/fxstart.pkl: [(name, [programs in the chip's form], head 16 bytes, ms of the picture per cycle)]"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl','@BO3@/build/wf2/post/dz']; sys.argv=['x']
import importlib, pickle, pics; from pics import *
# name, picture, draw hash, marks white / one picture / weighed (-1 = no soft edge), shaded pixels of the recorded fire picture + calm picture
W=[('A blood one picture',3,'5251ee8f',(1.,1.,-1.),2921164),('B blood + soft edge',3,'5251ee8f',(1.,1.,1.),422080),('C blood levels + soft edge',3,'c2c177ac',(1.,1.,1.),408764),('D glow + soft edge',3,'03118491',(1.,1.,1.),333628),('E glow + fog + soft edge',2,'8075d790',(1.,1.,1.),200000)]
R=[]; T=templates()
for name,k,h,m,px in W:
    M=marks(k); H=next(x for x in M if x.startswith(h)); t,v,_,_=M[H]; w=dict(v); w[0]=(w[0][0],)+m; L=[]
    for g in ('fx4gen','fx3gen'):
        G=importlib.import_module(g); p,con=G.assemble(t); L.append((fill(p,[(i,0,P) for i,P in con.items()],w),9))
    q=finish(L); R.append((name,[x[0] for x in q],bytes(T[t].head[:16]),px/12e6)); print(name,t,'units',[len(x[0])//16 for x in q],'registers',[x[1] for x in q],'%.4f ms per cycle'%(px/12e6),bytes(T[t].head[:16]).hex())
pickle.dump(R,open('@BO3@/build/wf2/post/dz/x/fxstart.pkl','wb'))
