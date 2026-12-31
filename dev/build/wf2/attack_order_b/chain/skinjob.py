"""skinjob.py snap(r20|fire): runs the whole changed job program r_model_skin (translated) on a memory copy of the running game:
 1. a bone job of a figure of the picture before (surfaces of the picture, bone data that is left in memory): version 19 against mine: same matrices and bone commands, the figure is noted
 2. the same with a finished camera: works at once
 3. all figures of that picture noted by hand, then the extra job: table and lists; the result is kept for litjob (sim/after_<snap>.bin)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); ARG=sys.argv[1:]
import snap, simlib, struct, numpy as np, collections, pickle
from litjob import start, setup, HEAD, TABLE
from ents import entries  # noqa
MARK=0x0c0a11ed; CULLEA=0x32a14000; ROOM=0x379b00; VR=0xc50d6000; H='@BO3@/build/wf2/attack_order_b/'
IMG={'skin19':'@BO3@/build/spe/new/r_model_skin.bin','skin':H+'part/out/r_model_skin.bin'}
def groups(m,fd):
    """figures of a picture: list of (first place, number of places, size in bytes, first offset, bytes of matrices) made from the surface entries: neighbours whose matrices follow each other"""
    used=m.u(fd+0xca614); i=0; G=[]; last=None; A=m.arr(fd,used//4+16).astype(np.int64)
    return A,used
def command(ents,n,size,bones,data,origin,mask=(0,)*6,mark=0):
    c=bytearray(0xe0); c[0:8]=simlib.P32(ents,data); c[8:32]=simlib.P32(*mask); c[32:44]=struct.pack('>3f',*origin); struct.pack_into('>4H',c,44,n,1,size,bones); c[52:56]=simlib.P32(mark); return bytes(c)
def job(s,m,cmd):
    s.R(0,0x3fffc); s.R(1,0x3f400,0x8000); s.R(3,0x7180); s.R(4,0x10000); s.X(0x4000+0x1638); s.L(94976,m.arr(0x2552200,216).tobytes()); s.L(0x19c50,simlib.P32(94976,0,0,0))
    s.L(0x17180,cmd); s.L(0x19c00,simlib.P32(0x17180,0,0,0)); s.R(0,0x3fffc); s.R(1,0x3f400,0x8000); s.R(3,0x17180); s.X(0x4880,None,60); s.R(0,0x3fffc); s.R(1,0x3f400,0x8000); s.X(0x4000+0x1820)
def shared(s,m,fd):
    b=bytearray(m.arr(0x2552200,216).tobytes()); struct.pack_into('>I',b,360,fd); return bytes(b)
class M2:
    """memory copy whose shared table belongs to the picture fd"""
    def __init__(s,m,fd): s.m=m; s.t=np.frombuffer(shared(None,m,fd),'>u4')
    def arr(s,a,n,t='>u4'): return s.t if a==0x2552200 else s.m.arr(a,n,t)
    def u(s,a): return s.m.u(a)
def run(ver,name,s,extra=()): 
    O,txt,rc=simlib.run(ver,setup(name)+[('-',VR,0x200000,0)],s,'k_'+ver,dict(SECS=60)); assert rc==0,txt[-3000:]; return O
def load(s,ver):
    s.L(0,bytes(0x40000)); s.L(0x4000,open(IMG[ver],'rb').read())
if __name__=='__main__':
    name=ARG[0]; m=snap.S(name); cur=m.u(0xe0be58); fd={0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[cur]; pool=m.u(fd+0xca508); pic=m.u(fd+0xca60c); A,used=groups(m,fd); org=[m.f(0x2552200+0x11c+4*i) for i in range(3)]
    print('picture',pic,'fd %x pool %x'%(fd,pool),'origin',org,'eye',[m.f(fd+0x85100+4*i) for i in range(3)])
    # skinned entries of the picture (chains of 36 bytes with ascending matrices)
    E=[]; i=0
    while i<used//4-9:
        w=int(A[i]); p=int(A[i+1]); nb=int(A[i+3])>>16&255; fb=int(A[i+3])>>24
        if 0<=w<0x80000 and w%128==0 and 0x30000000<=p<0x3a000000 and p%16==0 and nb and int(m.u(p+20))&0x80 and m.u(p+48)>>28==3: E.append((4*i,w,p,nb,fb)); i+=9
        else: i+=1
    print(len(E),'surfaces with bones,',len({e[1] for e in E}),'different places of matrices')
    F=[]                                                             # one note per run of neighbouring surfaces
    for e in E:
        if F and F[-1][-1][0]+36==e[0] and 0<=e[1]-F[-1][-1][1]<=48*F[-1][-1][3]+127: F[-1].append(e)
        else: F.append([e])
    print(len(F),'figures; surfaces per figure',collections.Counter(len(f) for f in F).most_common(12))
    m2=M2(m,fd); cull=open(H+'cull/cull.bin','rb').read(); cull+=bytes(-len(cull)%16)
    # 1. one bone job
    f=max((f for f in F if max(e[3]+e[4] for e in f)<=26),key=lambda f: len(f)); size=36*len(f); off=f[0][1]; ln=max(e[1] for e in f)-off; R={}
    data=0x27156e0 if name=='fire' else [a for a in range(0x2715000,0x2716000,32)][0]
    for ver,ready in (('skin19',0),('skin',0),('skin',1)):
        s=simlib.Script(); load(s,ver); s.M(CULLEA,cull); s.M(pool+HEAD,simlib.P32(pic-2,pic if ready else pic-2,0,7,7)); s.M(pool+HEAD+0x80,m.arr(fd+0x85080,16).tobytes()+m.arr(fd+0x85100,4).tobytes()); job(s,m2,command(fd+f[0][0],len(f),size,26,data,org,(0xffffffc0,0,0,0,0,0)))
        s.D(VR+off,0x2000); s.D(pool+ROOM+(off>>7)*144,0x3000); s.D(pool+HEAD,0x200); s.D(pool+TABLE,0x8000); s.D(fd+0xda260,16); O=run(ver,name,s); X=[o[2] for o in O if o[0]=='X']; D=[o[2] for o in O if o[0]=='D']; R[ver,ready]=D
        h=struct.unpack('>64I',D[2][:256]); it=struct.unpack('>5I3f',D[2][256:288]); t=np.frombuffer(D[3],'>u4'); print(ver,'camera finished' if ready else 'camera not yet','cycles',X[1][2],'transfers',X[1][6],'line',h[:5],hex(h[8]),'note',[hex(x) for x in it[:5]],it[5:],'table',collections.Counter(hex(int(x)) for x in t).most_common(3),'memory',struct.unpack('>4I',D[4])[2]-m.u(fd+0xda268))
    print('matrices and bone commands the same:',[R['skin19',0][k]==R['skin',r][k] for r in (0,1) for k in (0,1)],'matrices not zero:',any(R['skin',0][0]))
