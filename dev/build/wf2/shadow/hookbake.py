"""hookbake.py list [margin]: for the static model draws of a sun list of r20 (state recorded at the hook place): triangles left by the fixed lists, sizes, number of table entries"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow'); import numpy as np, struct; from bake import keep; import view as V
def recs(t): return np.fromfile('@BO3@/build/wf2/shadow/run/hook%d.bin'%t,'>u4').reshape(-1,1316)
def f4(x): return np.frombuffer(x.astype('>u4').tobytes(),'>f4').astype(np.float32)
def sunrows(i): fb=V.w(0xe0be58); return np.frombuffer(V.rd(fb+0xf0d60+480*i+0x80,64),'>f4').reshape(4,4).astype(np.float64)
def geo(r):
    R=r[:512].reshape(128,4); rec=r[528:560]; xs=r[560:592]; st=r[592:640]; mat=f4(st[24:40]).reshape(4,4).astype(np.float64); w=int(st[8]); n=int(R[83][0])&0x7fffffff; pos=(int(rec[13])+int(xs[8]))&0xffffffff; q=f4(xs[:4]).astype(np.float64)
    I=np.frombuffer(V.rd((0x30000000 if w>>31 else 0xc0000000)+(w&0x7fffffff),2*n),'>u2').astype(np.int64); lo,hi=int(I.min()),int(I.max()); P=np.frombuffer(V.rd((0x30000000 if pos>>31 else 0xc0000000)+(pos&0x7fffffff)+8*lo,8*(hi-lo+1)),'>i2').reshape(-1,4)[:,:3].astype(np.float64); return I,lo,P,q,mat,n,w,pos
if __name__=='__main__':
    t=int(A[0]); mg=float(A[1]) if len(A)>1 else 1/64; d=recs(t); VP=sunrows(t-23); L=[]
    vr=[0,0]
    for r in d:
        w_=int(r[600]); p_=(int(r[528+13])+int(r[560+8]))&0xffffffff
        if not w_>>31 or not p_>>31: vr[0]+=1; vr[1]+=(int(r[83*4])&0x7fffffff)//3; continue
        I,lo,P,q,mat,n,w,pos=geo(r); W=(P*q[3]+q[:3])@mat[:3,:3]+mat[3,:3]; X=512*(W@VP[:3,0]); Y=-512*(W@VP[:3,1]); T=(I-lo).reshape(-1,3); out=np.zeros(len(T),np.int64); keep(X,Y,T,mg,1,out); L.append((len(T),int((out==0).sum()),len(P),n))
    L=np.array(L); print('data in chip memory (left as they are): %d draws, %d triangles'%tuple(vr)); print('list',t,'margin %g'%mg,'draws',len(L),'triangles',L[:,0].sum(),'->',L[:,1].sum(),'draws that vanish',(L[:,1]==0).sum(),'corner range max',L[:,2].max())
    for lim in (0,8,16,24,32,48,64,96): b=L[L[:,0]>=lim]; print('  only >= %d triangles: %d draws, saves %d, list bytes (128) %d'%(lim,len(b),(b[:,0]-b[:,1]).sum(),((b[:,1]*6+127)//128*128).sum()))
