"""shots1.py prefix alt neu [n]: pixels where all pictures of one kind lie outside of all of the other kind (console pictures)"""
import numpy as np, zlib, struct, sys, os
def png(p):
    b=open(p,'rb').read(); i=8; d=b''
    while i<len(b):
        n,=struct.unpack_from('>I',b,i); t=b[i+4:i+8]
        if t==b'IHDR': w,h,bd,ct=struct.unpack_from('>IIBB',b,i+8)
        if t==b'IDAT': d+=b[i+8:i+8+n]
        i+=12+n
    c={2:3,6:4,0:1}[ct]; st=w*c+1; r=np.frombuffer(zlib.decompress(d),np.uint8).reshape(h,st); o=np.zeros((h,w*c),np.uint8)
    for y in range(h):
        f=r[y,0]; x=r[y,1:].astype(np.int32); up=o[y-1].astype(int) if y else np.zeros(w*c,int)
        if f==0: o[y]=x
        elif f==2: o[y]=(x+up)&255
        elif f==1:
            for k in range(c): o[y,k::c]=np.cumsum(x[k::c])&255
        else:
            L=[0]*c; UL=[0]*c; q=o[y]
            for i2 in range(w*c):
                a=L[i2%c]; b_=int(up[i2]); cc=UL[i2%c]
                if f==3: p=(a+b_)//2
                else:
                    pp=a+b_-cc; pa,pb,pc=abs(pp-a),abs(pp-b_),abs(pp-cc); p=a if pa<=pb and pa<=pc else b_ if pb<=pc else cc
                v=(int(x[i2])+p)&255; q[i2]=v; L[i2%c]=v; UL[i2%c]=b_
    return o.reshape(h,w,c)[:,:,:3].astype(np.int16)
if __name__=='__main__':
    D='@BO3@/logs/shots/'; pre,al,ne=sys.argv[1:4]; L=sorted(f for f in os.listdir(D) if f.startswith(pre+'_') and f.endswith('.png')); A=np.stack([png(D+f) for f in L if al in f[len(pre):]]); N=np.stack([png(D+f) for f in L if ne in f[len(pre):]]); print(A.shape,N.shape)
    def out(A,N): return np.maximum(np.maximum(A.min(0)-N.max(0),N.min(0)-A.max(0)),0).max(-1)
    n=len(A); d=out(A,N); e=out(np.stack([A[0],N[0],A[2],N[2]][:n]),np.stack([A[1],N[1],A[3],N[3]][:n])) if n>=4 else d*0
    print('sets apart by > 0 1 2 4 8: old/new', [int((d>t).sum()) for t in (0,1,2,4,8)], ' mixed groups (noise)', [int((e>t).sum()) for t in (0,1,2,4,8)])
    ys,xs=np.nonzero(d>1); G={}
    for x,y in zip(xs,ys): G.setdefault((int(x)//40*40,int(y)//40*40),[]).append(int(d[y,x]))
    for k,v in sorted(G.items(),key=lambda q:-len(q[1]))[:25]: print('   block',k,len(v),'pixels, largest',max(v))
