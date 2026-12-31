"""t_cloud.py [n]: the machine code of cloud.c / cloud.S in the PPE interpreter
1. the recorded clouds of frame1..3 (matrices, sizes, drops of the recording): every drop of which a corner can lie in the view must be in the list, order and corner numbers right, stream address put back
2. n random cameras, boxes, sizes (also looking along the box, rolled, very large sizes); 3. everything unknown is left to the game; 4. price with the cost model"""
import sys, struct, random; sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/vp','@BO3@/build/wf2/fx/pc']
import ppcrun, cload, numpy as np
from rain2 import *
N=int(sys.argv[1]) if len(sys.argv)>1 else 300; D='@BO3@/build/wf2/fx/pc/cl/'; AT=0xd42000; CLW=0x2c9e280
code,sym=cload.build([D+'cloud.S',D+'cloud.c'],AT,out='fxcloud'); m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/fire')
print('code',len(code),'bytes'); FE=[0x1997400,0x1a8ac80]; SS,CS,AR=0x40000000,0x40004000,0x40006000; m.map(0x40000000,0x10000); m.map(0xcdc00000,0x100000); m.write(AT,code)
VSE=m.r32(0x13bacf0+8); assert VSE==0x301cab0
calls=[]
def draw(m): calls.append((m.regs.r[3]&0xffffffff,m.regs.r[4]&0xffffffff,[m.r32((m.regs.r[5]&0xffffffff)+4*i) for i in range(3)],m.r32((m.regs.r[4]&0xffffffff)+4))); return 0
m.hook(0x424890,py=draw)
posb=m.r32(0x1967880+108); idxb=m.r32(0x1967880+112); PEA=0x30000000+(posb&0x7fffffff)+16
def setup(C,fe,n=1024,first=0,eye=(0,0,0)):
    """fills source state, command state, streams like the function 3df310 does right before the call"""
    ss=np.zeros(8192//4,'>f4'); W=C[376:380].copy(); ss[0:16]=W.ravel(); VP=C[372:376].astype(np.float64).copy(); e=np.array(eye,float); VP[3]=VP[3]-(e[0]*VP[0]+e[1]*VP[1]+e[2]*VP[2]); ss[6384//4:6384//4+16]=VP.ravel(); ss[7184//4:7184//4+3]=e; ss[3072//4:3072//4+4]=C[388]
    b=bytearray(ss.tobytes()); struct.pack_into('>I',b,6248,fe); struct.pack_into('>I',b,7212,0); m.write(SS,bytes(b))
    m.write(CS,bytes(0x1000)); m.w32(CS+1160,0x13bacf0); m.w32(CS+160,0x40007000); m.w32(CS+164,idxb); m.w32(CS+176,posb+16); m.w32(CS+180,posb); m.write(AR,struct.pack('>4I',2*n,6*first,5,0))
def call(): calls.clear(); return m.call(AT,CS,CS+160,AR,regs={'r29':SS,'r30':0,'r31':CS})
def visible(C,pos,exact_tc=True):
    tc=np.array([[0,0],[0,1],[1,0],[1,1]],float); w=pos[:,:1]*C[376]+pos[:,1:2]*C[377]+pos[:,2:3]*C[378]+C[379]; c=np.zeros((len(pos),4,4))
    for k in range(4):
        q=(tc[k,0]-.5)*C[388,:2]+(tc[k,1]-.5)*C[388,2:]; v=w+q[0]*C[400]+q[1]*C[401]; c[:,k]=v[:,1:2]*C[373]+v[:,:1]*C[372]+v[:,2:3]*C[374]+w[:,3:4]*C[375]
    x,y,w=c[...,0],c[...,1],c[...,3]; return ~((x>w).all(1)|(x<-w).all(1)|(y>w).all(1)|(y<-w).all(1)|(w<=0).all(1))
def check(C,pos,name,n=1024,first=0,show=1):
    vis=visible(C,pos[first:first+n]); r=call(); assert not r.abi,r.abi; W=[m.r32(CLW+4*i) for i in range(12)]; assert m.r32(CS+164)==idxb,'stream address not put back'
    if not calls: got=np.zeros(0,int)
    else:
        (cs,st,ar,ix),=calls; assert (cs,st)==(CS,CS+160) and ar[2]==5
        if ix==idxb: return None
        ib=m.r32(int(np.frombuffer(m.read(SS+6248,4),'>u4')[0])+0xca210); off=ix-m.r32(ib+12); assert 2*(30720-12288)<=off and off+3*ar[0]*2<=61440 and ar[1]==0,(hex(ix),ar)
        L=np.frombuffer(m.read(m.r32(ib+16)+off,6*ar[0]),'>u2').reshape(-1,6).astype(int); got=L[:,0]//4; assert (L==got[:,None]*4+np.array([0,1,2,2,1,3])).all() and (np.diff(got)>0).all(),'list wrong'
    assert len(got)==0 or (got.min()>=first and got.max()<first+n)
    s=np.zeros(n,bool); s[got-first]=1; miss=(vis&~s).sum(); assert miss==0,(name,'missing drops',miss)
    if show: print('  %s: inside %d, in the list %d of %d, instructions %d'%(name,vis.sum(),len(got),n,r.n))
    return vis.sum(),len(got),r
if __name__=='__main__':
    recs=[]
    for f in ('frame1','frame2','frame3'):
        mm=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%f); D_=[d for d in frame(mm,consts=True,allstate=True) if d.vp==0x3301cab0]; raw=mm.b(0x30000000+((D_[0].off[0]&0x7fffffff)),12288); m.write(PEA,raw); pos=np.frombuffer(raw,'>i2').reshape(-1,3)/32767.; a=b=0
        for k,d in enumerate(D_):
            C,_,_,_=quads(mm,d); setup(C,FE[0],eye=(856.,-5330.,127.)); q=check(C,pos,f+' cloud %d'%(k+1)); a+=q[0]; b+=q[1]; recs.append((raw,C))
        print(f,'inside',a,'in the lists',b,'work memory',['%x'%m.r32(CLW+4*i) for i in range(12)]); m.w32(CLW+4,0)
    rng=np.random.default_rng(5); T=[0,0,0]; left=0; pos=np.frombuffer(recs[-1][0],'>i2').reshape(-1,3)/32767.
    for t in range(N):
        a,b_,r=rng.uniform(-3.15,3.15),rng.uniform(-1.57,1.57),rng.uniform(-3.15,3.15)*(t%3==0); cy,sy,cp,sp,cr,sr=np.cos(a),np.sin(a),np.cos(b_),np.sin(b_),np.cos(r),np.sin(r)
        fw=np.array([cp*cy,cp*sy,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); rt,up=rt*cr+up*sr,up*cr-rt*sr; C=np.zeros((512,4)); fx,fy=rng.uniform(.5,6),0; fy=fx*rng.uniform(1,2)
        VP=np.zeros((4,4)); VP[:3,0]=rt*fx; VP[:3,1]=up*fy; VP[:3,3]=fw; VP[3,2]=4; C[372:376]=VP; C[400,:3]=rt; C[401,:3]=up; C[402,:3]=fw
        s=rng.choice([64,300,800,900,2500]); M=np.linalg.qr(rng.normal(size=(3,3)))[0] if t%2 else np.eye(3); C[376:379,:3]=M*s; C[379,:3]=rng.uniform(-1.2,1.2,3)*s; C[379,3]=1; C[388]=rng.uniform(-1,1,4)*rng.choice([.5,3,30,200]); C=C.astype(np.float32)
        n=1024 if t%4 else int(rng.integers(1,1025)); first=0 if t%5 else int(rng.integers(0,(2048-n)//8+1))*8; m.write(PEA,recs[-1][0]); setup(C,FE[t&1],n,first,eye=rng.uniform(-9000,9000,3)*(t%7>0)); q=check(C,pos,'camera %d'%t,n,first,show=0)
        if q is None: left+=1; continue
        T[0]+=n; T[1]+=q[0]; T[2]+=q[1]
    print('random cameras',N,'drops',T[0],'inside',T[1],'in the lists',T[2],'left to the game',left,'missing 0')
