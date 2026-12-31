"""eqtest.py [names]: old template against new template with random and with special inputs (own small interpreter with numpy, 32 bit / 16 bit / 12 bit numbers as the chip's instructions ask for)
compares what reaches the picture: colour (cut to 0..1) times alpha and alpha itself, in steps of 1/255; for the templates drawn with ONE, ONE the colour itself"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src']
from fxlib import *; import fxgen, numpy as np; np.seterr(all='ignore'); f32=np.float32
from simtool import N3,N2,N0
swp=lambda x:(x>>16)|((x&0xffff)<<16)
def dec(p):
    L=[]; o=0
    while o+16<=len(p):
        w=[swp(x) for x in struct.unpack_from('>4I',p,o)]; o+=16; op=w[0]>>24&63; n=3 if op in N3 else 2 if op in N2 else 0 if op in N0 else 1; k=None
        if any(v&3==2 for v in w[1:1+n]): k=[struct.unpack('>f',struct.pack('>I',swp(x)))[0] for x in struct.unpack_from('>4I',p,o)]; o+=16
        L.append((w,op,n,k))
        if w[0]&1: break
    return L
FMIN=0 if '-f' in A else 1/2048; NEG='-n' not in A
half=lambda x:x.astype(np.float16).astype(f32)
def run(p,IN,TX,N,out32=False):
    R=np.zeros((64,4,N),f32); H=np.zeros((64,4,N),f32); CC=np.zeros((4,N),f32)
    def put(h,d,c,v,m):
        T=H if h else R; v=half(v) if h else v; T[d,c]=np.where(m,v,T[d,c])
        if h:                                                  # a half register is half of a full one: keep both views
            r=d>>1; hh=H[(r<<1)+0:(r<<1)+2]; b=np.ascontiguousarray(hh.reshape(8,N)).astype(np.float16).view(np.uint16)
            for q in range(4): R[r,q]=(b[2*q].astype(np.uint32)<<16|b[2*q+1]).view(f32) if 0 else R[r,q]
            HV[r]=1
        else:
            b=R[d].view(np.uint32); hv=np.empty((8,N),np.uint16); hv[0::2]=(b>>16).astype(np.uint16); hv[1::2]=(b&0xffff).astype(np.uint16)
            if d<32: H[2*d:2*d+2]=hv.view(np.float16).astype(f32).reshape(2,4,N) if 0 else H[2*d:2*d+2]
    HV={}
    for w,op,n,k in dec(p):
        if op in (61,62,0): continue
        S=[]; at=w[0]>>13&15
        for j in range(n):
            v=w[1+j]; t=v&3; r=v>>2&63; sw_=[v>>(9+2*c)&3 for c in range(4)]
            if t==0: x=(H if v>>8&1 else R)[r]
            elif t==1: x=IN[at]
            else: x=np.array(k,f32)[:,None]*np.ones((1,N),f32)
            x=np.stack([x[c] for c in sw_]); ab=v>>29&1 if j==0 else v>>18&1
            if ab: x=np.abs(x)
            if v>>17&1: x=-x
            if (w[0]>>22&3)==2 and 0: x=x
            S.append(x)
        a=S[0] if S else None; b=S[1] if n>1 else None; c_=S[2] if n>2 else None; e=lambda q:np.stack([q]*4); dp=lambda m:e(sum(a[i]*b[i] for i in range(m)))
        if op==1: r=a
        elif op==2: r=a*b
        elif op==3: r=a+b
        elif op==4: r=a*b+c_
        elif op==5: r=dp(3)
        elif op==6: r=dp(4)
        elif op==8: r=np.minimum(a,b)
        elif op==9: r=np.maximum(a,b)
        elif op in (10,11,12,13,14,15): r=(a<b if op==10 else a>=b if op==11 else a<=b if op==12 else a>b if op==13 else a!=b if op==14 else a==b).astype(f32)
        elif op in (23,24): r=TX(w[0]>>17&15,a,op,[w[1]>>(9+2*c)&3 for c in range(4)])
        elif op==26: r=e(1/a[0])
        elif op==27: r=e(1/np.sqrt(np.abs(a[0])))
        elif op==28: r=e(np.exp2(a[0]))
        elif op==29: r=e(np.log2(np.abs(a[0])))
        elif op==56: r=dp(2)
        elif op==58: r=a/b[0]
        elif op==59: r=a/np.sqrt(np.abs(b[0]))
        elif op==31: r=a*b+(1-a)*c_
        else: raise Exception('op %d'%op)
        r=r.astype(f32); sc=w[2]>>28&7
        if sc: r=r*(1,2,4,8,1,.5,.25,.125)[sc]
        pr=w[0]>>22&3
        if pr==1: r=half(r)
        elif pr==2: r=np.clip(np.round(r*1024)/1024,-2,2-1/1024.).astype(f32)
        if w[0]>>31: r=np.where(np.isnan(r),0,np.clip(r,0,1)).astype(f32)
        cond=w[1]>>18&7; cs=[w[1]>>(21+2*c)&3 for c in range(4)]; d=w[0]>>1&63; h=w[0]>>7&1; mask=w[0]>>9&15; newcc=[]
        for c in range(4):
            if not mask>>c&1: continue
            m=np.zeros(N,bool); z=CC[cs[c]]
            if cond&1: m|=z<0
            if cond&2: m|=z==0
            if cond&4: m|=z>0
            if cond==7: m[:]=True
            if w[0]>>8&1: newcc.append((c,m,r[c]))
            if not w[0]>>30&1: T=H if h else R; T[d,c]=np.where(m,half(r[c]) if h else r[c],T[d,c])
        for c,m,v in newcc: CC[c]=np.where(m,v,CC[c])
    return H[0].copy() if not out32 else R[0].copy()
LEV=[(0,1,0,1),(0,1,1/3.,1/3.),(.141991,.830769,.313726,.647059),(.2,.8,0,1),(0,1,1,0),(0,.644483,.0588235,1),(0,1,0,0),(0,1,.2,1),(.3,1,.9,.1),(0,1,1,1)]
def inputs(rng,N,white,one):
    u=lambda *s:rng.random(s,dtype=f32); IN=np.zeros((16,4,N),f32); q=lambda x:np.round(x*255)/255
    c=q(u(4,N)); c=np.where(u(4,N)<.08,0,np.where(u(4,N)<.08,1,c)); IN[1]=c; IN[11]=c                # COL0 and TEX7 (same colour)
    IN[8]=np.where(u(4,N)<.1,0,np.where(u(4,N)<.1,1,u(4,N)))                                          # TEX4 fog
    f=np.where(u(N)<.2,0,np.where(u(N)<.2,1,u(N))); f=np.where((f>0)&(f<FMIN),0,f)      # the old programs ask 'f in steps of 1/1024 is 0': below 1/2048 they show only the first picture, the new ones blend
    near=u(N)<.2; dist=np.where(near,.14+3.7*u(N),4*(2500**u(N))); z=np.where(near,1+.0015625/dist,3.9375/dist); dD=np.where(u(N)<.5,dist+u(N)*60*(u(N)<.8),4*(2500**u(N))); dD=np.where(near&(u(N)<.3),dist+u(N),dD)
    if NEG: k=u(N); z=np.where(k<.12,-(10.**(-6+7*u(N))),np.where(k<.13,0,np.where(k<.17,1+10.**(-5+6*u(N)),np.where(k<.2,1.,z))))      # sprites that pass through the plane of the camera: the interpolated own depth can be anything
    D_=np.where(u(N)<.1,0,np.where(dD<4,1+.0015625/np.maximum(dD,.13),3.9375/dD)); s=np.where(u(N)<.25,0,1/(1+62.75*u(N)))
    IN[12]=np.stack([f,u(N)*2,z,s]); IN[4]=np.stack([u(N),u(N),u(N),u(N)]); IN[10]=np.stack([u(N),u(N),u(N),np.ones(N,f32)]); 
    t=lambda:np.where(u(4,N)<.12,0,np.where(u(4,N)<.12,1,q(u(4,N))))
    p1=t(); p2=t(); m1=t(); m2=t(); a0=u(N)<.15; p1[:,a0]=0
    if white: m1[:]=1; m2[:]=1
    if one: b=u(N)<.5; p2=np.where(b,p1,p2); m2=np.where(b,m1,m2); IN[12][0]=np.where(b,IN[12][0],0)      # the two pictures are the same: equal coordinates (then the masks are equal too) or no blending
    def TX(unit,co,op,sw):
        if unit==1: return np.stack([D_,D_*0,D_*0,D_*0+1]).astype(f32)
        second=sw[0]==2; return ((p2 if second else p1) if unit==0 else (m2 if second else m1)).astype(f32)
    return IN.astype(f32),TX,dict(z=z,D=D_,s=s,f=f,p1=p1,c=c)
def numbers(name,k,lev,sc,ti,fl,ex,des,marks):
    V={'d':(des,marks[0],marks[1],0),'e':(ex,0,9.28,1/ex),'k':(k,0,0,0),'l':lev,'s':(sc,0,0,0),'t':(*ti,1),'f':(fl,0,0,0),'n':(3.9375,.0015625,0,0)}; return {i:V[x] for i,x in enumerate(fxgen.ROLE[name])}
def test(name,T,rng,N=20000,verbose=False,err=None):
    t=T[name]; r=fxgen.ROLE[name]; p,c=fxgen.asm(fxgen.text(name)); con=[(i,0,P) for i,P in c.items()]; W=collections.Counter(); worst=[]
    if err: p=err(p)
    for white in (0,1):
        if 'k' not in r and not white: continue
        for one in (0,1):
            for lev in LEV if 'l' in r else LEV[:1]:
                for k,sc,ti,fl,ex,des in [(10,1,(.4867,.681,.8058),0,.1077,0),(128,1,(1,1,1),0,.1077,0),(0,1,(0,0,0),0,.5,0),(3,2,(1,.2,.05),1,.3,0),(10,1,(.4867,.681,.8058),0,1.2,.6)]:
                    if fl and 'f' not in r: continue
                    IN,TX,I=inputs(rng,N,white,one); v0=numbers(name,k,lev,sc,ti,fl,ex,des,(0,0)); v1=numbers(name,k,lev,sc,ti,fl,ex,des,(white,one)); o=run(fill(t.prog,t.con,v0),IN,TX,N,out32=t.head[1]&0x40); n=run(fill(p,con,v1),IN,TX,N)
                    cl=lambda x:np.where(np.isnan(x),0,np.clip(x,0,1)); o,n=cl(o),cl(n)
                    if name in fxgen.GUARD: d=np.abs(o-n)*255
                    else: d=np.concatenate([np.abs(o[:3]*o[3]-n[:3]*n[3]),np.abs(o[3:]-n[3:])])*255
                    m=d.max(0); thin=(I['z']>1)&(I['z']<1.0001); W['own depth 1..1.0001 (left out)']+=int(thin.sum()); W['of them >1']+=int((m[thin]>1).sum()); m=np.where(thin,0,m); W['pixels']+=N; W['own depth <= 0']+=int((I['z']<=0).sum()); W['>0.5']+=int((m>.5).sum()); W['>1']+=int((m>1).sum()); W['>2']+=int((m>2).sum()); i=int(m.argmax()); worst.append((float(m[i]),white,one,lev,k,sc,ti,fl,ex,des,{q:np.round(x[...,i],5).tolist() for q,x in I.items()},np.round(o[:,i],4).tolist(),np.round(n[:,i],4).tolist(),int((m>1).sum())))
    worst.sort(key=lambda x:-x[0]); print(name,dict(W),'largest %.2f'%worst[0][0])
    if verbose or W['>1']: [print('    ',x) for x in worst[:4]]
    return W
if __name__=='__main__':
    T=templates(); rng=np.random.default_rng(5)
    for n in [a for a in A if a[0]!='-'] or list(fxgen.ROLE): test(n,T,rng,verbose='-v' in A)
