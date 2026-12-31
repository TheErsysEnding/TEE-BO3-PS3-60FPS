"""kd.py: drops of a cloud sorted into groups (halves again and again along the longest side), share of the drops in groups whose box touches the view, for the recorded pictures"""
import sys; sys.path[:0]=['@BO3@/build/wf2/vp','@BO3@/build/wf2/fx/pc']
from rain2 import *
def order(pos,leaf):
    out=[]
    def rec(ix):
        if len(ix)<=leaf: out.append(ix); return
        p=pos[ix]; ax=np.argmax(p.max(0)-p.min(0)); s=ix[np.argsort(p[:,ax],kind='stable')]; h=len(s)//2; rec(s[:h]); rec(s[h:])
    rec(np.arange(len(pos))); return out
def boxes(pos,G): return np.array([pos[g].min(0) for g in G]),np.array([pos[g].max(0) for g in G])
def seen(C,lo,hi):
    """box against the four planes, with the reach of a corner"""
    A=C[376:379]@C[372:376]*1.0 if 0 else None; VP=C[372:376].astype(float); W=C[376:380].astype(float); K=np.array([W[i,0]*VP[0]+W[i,1]*VP[1]+W[i,2]*VP[2] for i in range(3)]+[W[3,0]*VP[0]+W[3,1]*VP[1]+W[3,2]*VP[2]+VP[3]])
    q=abs(C[388]).sum(); a=abs(VP[:3]).sum(0); c=(lo+hi)/2; h=(hi-lo)/2; ok=np.ones(len(lo),bool)
    for ax in (0,1):
        for s in (1,-1): p=K[:,3]+s*K[:,ax]; ok&=(c@p[:3]+p[3]+h@abs(p[:3])+a[ax]*q+2)>=0
    return ok
if __name__=='__main__':
    for f in ('frame1','frame2','frame3'):
        m=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%f); T={}
        for d in frame(m,consts=True,allstate=True):
            if d.vp!=0x3301cab0: continue
            C,pos,tc,ix=quads(m,d); pos=pos[:1024]
            for leaf in (32,16,8,4,2,1):
                G=order(pos,leaf); lo,hi=boxes(pos,G); ok=seen(C,lo,hi); t=T.setdefault(leaf,[0,0,0]); t[0]+=1024; t[1]+=ok.sum()*leaf; t[2]+=int((np.diff(np.r_[0,ok.astype(int)])==1).sum())
        print(f,{k:('%.1f %%'%(100*v[1]/v[0]),'drops',int(v[1]),'runs',v[2]) for k,v in T.items()})
