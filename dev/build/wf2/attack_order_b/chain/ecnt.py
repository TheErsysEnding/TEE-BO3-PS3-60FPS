"""ecnt.py rec: figure triangles / transforms that stay when the camera is only known up to small changes (eye moved by up to r units, every element of the axes changed by up to e, fields of view by up to 0.5 %)"""
import sys; ARG=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from surf import *; from tric import fifo
def cam(d):
    """axes right, up, forward (unit) and tangents out of the rows c372..375 of the draw"""
    M=sm.vpm(d).astype(np.float64); A=M[:3]; r=A[:,0]; u=A[:,1]; f=A[:,3]; return r/np.linalg.norm(r),u/np.linalg.norm(u),f/np.linalg.norm(f),np.linalg.norm(f)/np.linalg.norm(r),np.linalg.norm(f)/np.linalg.norm(u)
def view2(d,U):
    W=world2(d,U)
    if W is None: return None
    r,u,f,tx,ty=cam(d); Q=W.astype(np.float64); return Q@r,Q@u,Q@f,tx,ty
def keep2(d,rho=2*3**.5,al=.02*3**.5,et=.005,px=.1,add=.02,V=None):
    I=sm.indices(d); U,inv=np.unique(I,return_inverse=True); v=view2(d,U) if V is None else V(d,U)
    if v is None: return None
    x,y,w,tx,ty=v; T=inv.reshape(-1,3); R=np.sqrt(x*x+y*y+w*w)*1.002
    kx=(al*1.05*(1+tx)+tx*et+tx/480)/tx; mx=rho*(1+tx*(1+et))/tx; ky=(al*1.05*(1+ty)+ty*et+ty/360)/ty; my=rho*(1+ty*(1+et))/ty
    X=x/tx; Y=y/ty; code=(X-w>kx*R+mx)*1|(-X-w>kx*R+mx)*2|(Y-w>ky*R+my)*4|(-Y-w>ky*R+my)*8|(w>1)*256
    A=code[T].astype(np.int64); a=A[:,0]&A[:,1]&A[:,2]; ww=np.where(w>1,w,1); a_=x/ww; b_=-y/ww; g=1/ww; P=lambda q,i:q[T[:,i]]
    x1,y1,g1=P(a_,1)-P(a_,0),P(b_,1)-P(b_,0),P(g,1)-P(g,0); x2,y2,g2=P(a_,2)-P(a_,0),P(b_,2)-P(b_,0),P(g,2)-P(g,0); ar=x1*y2-y1*x2; s=abs(x1)+abs(y1)+abs(x2)+abs(y2)
    Gx=g1*y2-g2*y1; Gy=g2*x1-g1*x2; G0=P(g,0)*ar-Gx*P(a_,0)-Gy*P(b_,0); N=np.sqrt(Gx**2+Gy**2+G0**2); F=480*360/tx/ty; m=(px*s*max(480/tx,360/ty)+add)/F
    out=(a&15)!=0; back=((a&256)!=0)&(-ar-m>rho*N); return I.reshape(-1,3),~out&~back,out,back
if __name__=='__main__':
    for rec in ARG or ['frame2','frame3']:
        m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); S=[d for d in L if d.step==15 and d.k=='SKIN']
        for r,e in ((0,0),(.5,.005),(1,.005),(1,.01),(2,.01),(2,.02),(4,.02),(4,.04),(8,.02)):
            n=t=v=em=0
            for d in S:
                z=keep2(d,r*3**.5,e*3**.5,.005 if r else 0)
                if z is None: continue
                n+=1; t+=int(z[1].sum()); v+=int(fifo(z[0][z[1]].reshape(-1))) if z[1].any() else 0; em+=not z[1].any()
            print(rec,'eye +-%g axes +-%g: triangles %d transforms %d empty %d of %d'%(r,e,t,v,em,n))
