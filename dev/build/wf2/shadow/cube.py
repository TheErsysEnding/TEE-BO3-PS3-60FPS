"""cube.py rec steps: test with the cube given by the unpacking constant c392 (position = value * w + xyz, value -32768..32767) against the six planes of the view volume
of every draw: how many draws are outside of one plane with the exact vertices (V), with the cube (Q), with the box of the vertices (B)"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1]; m=M(rec)
def cf(o): return np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4).astype(np.float64)
for st in map(int,sys.argv[2].split(',')):
    T=collections.defaultdict(lambda:[0]*10); k=-1; ratio=[]; wt=collections.Counter()
    for o in draws(m,(st,)):
        if isinstance(o,tuple): continue
        if not o.prim: k+=1; continue
        I=indices(o)
        if I is None: continue
        n=len(I)//3; t=T[k if st!=12 else 'depth']; t[0]+=1; t[1]+=n; f=o.G.get(0x1740,0); 
        if skinned(o): t[2]+=1; t[3]+=n; continue
        if f&15!=5: continue
        W=world(o,np.unique(I)); c=cf(o); MM=c[372:376]; 
        P=np.array([MM[:,3]+MM[:,0],MM[:,3]-MM[:,0],MM[:,3]+MM[:,1],MM[:,3]-MM[:,1],MM[:,2],MM[:,3]-MM[:,2]])          # rows
        d=W.astype(np.float64)@P[:,:3].T+P[:,3]; V=(d<0).all(0).any()
        s=c[392,3]; ce=c[392,:3]-.5*s; h=32767.5*s; A=c[376:379,:3]; cw=ce@A+c[379,:3]; pc=P[:,:3]@cw+P[:,3]; e=np.abs(P[:,:3]@A.T).sum(1)*h; Q=(pc+e<0).any()
        lo,hi=W.min(0),W.max(0); cb,hb=(lo+hi)/2,(hi-lo)/2; B=(P[:,:3]@cb+P[:,3]+np.abs(P[:,:3])@hb<0).any()
        if Q and not V: print('ERROR cube says outside but vertices inside',o.no)
        t[4]+=V; t[5]+=V*n; t[6]+=Q; t[7]+=Q*n; t[8]+=B; t[9]+=B*n; v=attr(o,0,np.unique(I))[:,:3]; ratio.append(np.ptp(v,axis=0).max()/65535); wt[o.no]=0
    print('step',st,'draws tri | skinned | V | Q cube | B box'); [print('  ',a,b) for a,b in T.items()]; r=np.array(ratio); print('   largest extent of the values / 65535: mean %.2f, quantiles %s'%(r.mean(),np.round(np.quantile(r,[.1,.25,.5,.75,.9]),2)))
