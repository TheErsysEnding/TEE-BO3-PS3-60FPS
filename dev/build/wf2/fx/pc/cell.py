"""cell.py: every drop of a cloud lies in a known cell (8 x 8 x 16, made so by the game itself: 3e4e88).  Share of the drops that are left when whole cells (or pieces of columns of cells) are tested against the view"""
import sys; sys.path[:0]=['@BO3@/build/wf2/vp','@BO3@/build/wf2/fx/pc']
from rain2 import *
def lfsr():
    a=0; r=511; O=[]
    for i in range(1024): O.append(a); a=(r>>1)^(-(r&1)&576); r=a
    return np.array(O)
L=lfsr()
def planes(C):
    VP=C[372:376].astype(float); W=C[376:380].astype(float); K=np.array([W[i,0]*VP[0]+W[i,1]*VP[1]+W[i,2]*VP[2] for i in range(3)]+[W[3,0]*VP[0]+W[3,1]*VP[1]+W[3,2]*VP[2]+VP[3]])
    q=abs(C[388]).sum(); a=abs(VP[:3]).sum(0); P=np.array([K[:,3]+K[:,0],K[:,3]-K[:,0],K[:,3]+K[:,1],K[:,3]-K[:,1]]); P[:2,3]+=a[0]*q+2; P[2:,3]+=a[1]*q+2; return P
def cells(P,sx,sy,sz):
    """visible blocks of sx x sy x sz cells as a mask over all blocks"""
    x=(np.arange(8//sx)+.5)*sx*.25-1; y=(np.arange(8//sy)+.5)*sy*.25-1; z=(np.arange(16//sz)+.5)*sz*.125-1; h=np.array([sx*.125,sy*.125,sz*.0625]); ok=np.ones((len(x),len(y),len(z)),bool)
    for p in P: ok&=p[0]*x[:,None,None]+p[1]*y[None,:,None]+p[2]*z[None,None,:]+p[3]+abs(p[:3])@h>=0
    return ok
OPT=((1,1,1),(2,1,1),(1,2,1),(2,2,1),(1,1,2),(2,1,2),(1,2,2),(2,2,2))
if __name__=='__main__':
    for f in ('frame1','frame2','frame3'):
        m=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%f); T={o:[0,0,0] for o in OPT}; ex=0; n=0
        for d in frame(m,consts=True,allstate=True):
            if d.vp!=0x3301cab0: continue
            C,pos,tc,ix=quads(m,d); P=planes(C); p=pos[:1024][L]; h=np.c_[p,np.ones(1024)]; ex+=(h@P.T>=0).all(1).sum(); n+=1
            for o in OPT:
                ok=cells(P,*o); t=T[o]; t[0]+=ok.sum()*o[0]*o[1]*o[2]; t[1]+=ok.any(2).sum(); r=np.diff(np.pad(ok,((0,0),(0,0),(1,1))).astype(int),axis=2); t[2]+=(r==1).sum(); assert (r==1).sum()==ok.any(2).sum()      # one run per column
        print(f,'clouds',n,'exact per drop %.1f %%'%(100*ex/1024/n),{o:'%.1f %% %d words'%(100*t[0]/1024/n,t[1]) for o,t in T.items()})
