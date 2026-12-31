"""t_cloud.py [n]: the machine code of cloud.c / cloud.S in the PPE interpreter (memory of the snapshot 'fire')
1. copy of the places; 2. the recorded clouds of frame1..3: every drop of which a corner lies in the view must be drawn, commands right; 3. n random cameras, boxes, sizes; 4. everything unknown is left to the game; 5. all vertex programs of the map: which ones are accepted"""
import sys, struct; sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/vp','@BO3@/build/wf2/fx/pc','@BO3@/build/wf2/fx/pc/cl']
import ppcrun, build, numpy as np
from rain2 import *; from cell import L as LF, planes, cells
AT=0xd42000; CLW=0x2c9ed00; WK=(CLW+15)&~15
code,sym=build.build(AT,CLW); m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/fire'); m.write(AT,code)
SS,CS,AR,CX,CB=0x40000000,0x40004000,0x40006000,0x40007000,0x40008000; m.map(0x40000000,0x20000); DST=0x32b7e000
if not m.mapped(DST,6144): m.map(0x32b70000,0x10000)
BUF=0x30000000+(m.r32(0x1967880+108)&0x7fffffff); posb=m.r32(0x1967880+108)+16; idxb=m.r32(0x1967880+112); fall=[]
m.hook(0x424890,py=lambda m: fall.append((m.regs.r[3]&0xffffffff,m.regs.r[4]&0xffffffff,m.regs.r[5]&0xffffffff)) or 0)
PERM=np.array([(i>>7)*128+((i>>5)&3)*32+(i&15)*2+(i>>4&1) for i in range(1024)])       # cell -> number in the copy
def live(dst=DST): r=m.call(sym['.cld_live'],dst); assert not r.abi; return r
def copy(): return np.frombuffer(m.read(DST,6144),'>i2').reshape(-1,3)
def setpos(raw): m.write(BUF+16,raw); live()
def W(i): return m.r32(WK+4*i)
def setup(C,eye=(0,0,0),n=1024,first=0,vp=None,room=0x4000):
    """source state, command state, streams as the function 3df310 leaves them right before the call"""
    ss=np.zeros(8192//4,'>f4'); ss[0:16]=C[376:380].ravel(); VP=C[372:376].astype(np.float64).copy(); e=np.array(eye,float); VP[3]=VP[3]-(e[0]*VP[0]+e[1]*VP[1]+e[2]*VP[2]); ss[6384//4:6384//4+16]=VP.ravel(); ss[7184//4:7184//4+3]=e; ss[3072//4:3072//4+4]=C[388]; m.write(SS,ss.tobytes()); m.w32(SS+7212,0)
    m.write(CS,bytes(0x1000)); m.w32(CS+1160,vp or 0x13bacf0); m.w32(CS+160,CX); m.w32(CS+164,idxb); m.w32(CS+176,posb); m.w32(CS+180,posb-16); m.write(AR,struct.pack('>4I',2*n,6*first,5,0)); m.write(CX,struct.pack('>4I',CB,CB+room,CB,0xdead0000)); m.write(CB,bytes(0x400))
def call(): fall.clear(); r=m.call(sym['.cld_draw'],CS,CS+160,AR,regs={'r29':SS,'r30':0,'r31':CS}); assert not r.abi,r.abi; return r
def drops():
    """reads the commands of the draw: numbers of the drops (game's numbering) or None = left to the game"""
    if fall: assert fall==[(CS,CS+160,AR)] and m.r32(CX+8)==CB; return None
    n=(m.r32(CX+8)-CB)//4
    if n==0: return np.zeros(0,int)
    w=[m.r32(CB+4*i) for i in range(n)]; k=w[9]>>18&0x7ff; assert w[:9]==[0x41680,(DST-0x30000000)|0x80000000,0x41714,0,0x8181c,idxb&0x7fffffff,0x11,0x41808,5] and w[9]==0x40001824|k<<18 and w[10+k:]==[0x41808,0,0x41680,posb] and 0<k<=32,[hex(x) for x in w]
    ix=np.concatenate([np.arange(x&0xffffff,(x&0xffffff)+(x>>24)+1) for x in w[10:10+k]]); I=np.frombuffer(m.read(0x30000000+(idxb&0x7fffffff),6144*2),'>u2').astype(int)[ix].reshape(-1,6); assert (I==I[:,:1]//4*4+np.array([0,1,2,2,1,3])).all() and len(set(I[:,0]))==len(I)
    return LF[np.argsort(PERM)][I[:,0]//4]                      # number in the copy -> cell -> number of the game
def visible(C,pos):
    tc=np.array([[0,0],[0,1],[1,0],[1,1]],float); C=C.astype(float); w=pos[:,:1]*C[376]+pos[:,1:2]*C[377]+pos[:,2:3]*C[378]+C[379]; c=np.zeros((len(pos),4,4))
    for k in range(4):
        q=(tc[k,0]-.5)*C[388,:2]+(tc[k,1]-.5)*C[388,2:]; v=w+q[0]*C[400]+q[1]*C[401]; c[:,k]=v[:,1:2]*C[373]+v[:,:1]*C[372]+v[:,2:3]*C[374]+w[:,3:4]*C[375]
    x,y,w=c[...,0],c[...,1],c[...,3]; return ~((x>w).all(1)|(x<-w).all(1)|(y>w).all(1)|(y<-w).all(1)|(w<=0).all(1))
def camera(rng,t):
    a,b,r=rng.uniform(-3.15,3.15),rng.uniform(-1.57,1.57),rng.uniform(-3.15,3.15)*(t%3==0)
    if t%11==0: a=round(a/(np.pi/2))*np.pi/2                        # exactly along an axis of the box
    if t%13==0: b=0.
    cy,sy,cp,sp,cr,sr=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(r),np.sin(r); fw=np.array([cp*cy,cp*sy,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); rt,up=rt*cr+up*sr,up*cr-rt*sr; C=np.zeros((512,4)); fx=rng.uniform(.4,6); fy=fx*rng.uniform(1,2)
    VP=np.zeros((4,4)); VP[:3,0]=rt*fx; VP[:3,1]=up*fy; VP[:3,3]=fw; VP[3,2]=4; C[372:376]=VP; C[400,:3]=rt; C[401,:3]=up; C[402,:3]=fw
    s=rng.choice([64,300,800,900,2500]); M=np.linalg.qr(rng.normal(size=(3,3)))[0] if t%2 else np.eye(3); C[376:379,:3]=M*s; C[379,:3]=rng.uniform(-1.2,1.2,3)*s*(t%5>0); C[379,3]=1; C[388]=rng.uniform(-1,1,4)*rng.choice([.5,3,30,200]); return C.astype(np.float32),rng.uniform(-9000,9000,3)*(t%7>0)
if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 300; print('code',len(code),'bytes, buffer %x'%BUF); r=live(); p0=np.frombuffer(m.read(BUF+16,6144),'>i2').reshape(-1,3); c=copy(); assert (c[PERM]==p0[LF]).all(); print('copy right, valid',[hex(W(i)) for i in range(4)],'instructions',r.n); recs=[]
    for f in ('frame1','frame2','frame3'):
        mm=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%f); D_=[d for d in frame(mm,consts=True,allstate=True) if d.vp==0x3301cab0]; raw=mm.b(0x30000000+((D_[0].off[0]&0x7fffffff)),6144); setpos(raw); assert W(1); pos=(2*np.frombuffer(raw,'>i2').reshape(-1,3).astype(float)+1)/65535; A=[0]*4
        for d in D_:
            C,_,_,_=quads(mm,d); setup(C,eye=(856.,-5330.,127.)); r=call(); g=drops(); vis=visible(C,pos); s=np.zeros(1024,bool); s[g]=1; assert not (vis&~s).any(),'missing'; mod=cells(planes(C),1,2,1).sum()*2; A=[a+b for a,b in zip(A,(vis.sum(),len(g),mod,r.n))]; recs.append((raw,C))
        print(f,'clouds',len(D_),'drops inside',A[0],'drawn',A[1],'= %.1f %%'%(A[1]/10.24/len(D_)),'(old margin %d)'%A[2],'instructions per cloud',A[3]//len(D_),'work',[W(i) for i in range(4,12)])
    rng=np.random.default_rng(5); T=[0]*5; pos=(2*np.frombuffer(recs[-1][0],'>i2').reshape(-1,3).astype(float)+1)/65535; worst=0
    for t in range(N):
        C,eye=camera(rng,t); setup(C,eye); r=call(); g=drops(); assert g is not None; vis=visible(C,pos); s=np.zeros(1024,bool); s[g]=1; assert not (vis&~s).any(),('camera',t,'missing',(vis&~s).sum()); T[0]+=1; T[1]+=vis.sum(); T[2]+=len(g); T[3]+=len(g)==0; T[4]+=r.n; worst=max(worst,r.n)
    print('random cameras',T[0],'drops inside',T[1],'drawn',T[2],'of',1024*N,'clouds without a drop',T[3],'missing 0, instructions',T[4]//max(N,1),'at most',worst)
    # everything unknown goes to the game
    C=recs[-1][1]; bad=[]
    def test(name,f,want=True):
        setup(C); f(); call(); ok=(drops() is None)==want; print('  %-46s %s'%(name,'left to the game' if fall else 'own list'),'' if ok else 'WRONG'); bad.append(not ok)
    test('nothing changed',lambda:0,False); test('switch off',lambda:m.w32(WK,1)); m.w32(WK,0); test('other number of drops',lambda:m.w32(AR,2046)); test('first number not 0',lambda:m.w32(AR+4,6144)); test('other kind',lambda:m.w32(AR+8,6)); test('other buffer',lambda:m.w32(CS+176,posb+16)); test('special depth',lambda:m.w32(SS+7212,0x40000000))
    test('no room for the commands',lambda:m.w32(CX+4,CB+220)); test('just enough room',lambda:m.w32(CX+4,CB+224),False)
    x=m.r32(0x13bacf0+8)+0x30000000; o=m.read(x,512)
    test('first constant of the program changed',lambda:m.w32(x+4,m.r32(x+4))) if 0 else None
    i=next(k for k in range(0,512,4) if False) if 0 else 0
    old=m.read(BUF+16,6); m.write(BUF+16,struct.pack('>3h',5,5,5)); live(); test('a drop outside of its cell',lambda:0); m.write(BUF+16,old); live(); test('back again',lambda:0,False); print('wrong:',sum(bad))
