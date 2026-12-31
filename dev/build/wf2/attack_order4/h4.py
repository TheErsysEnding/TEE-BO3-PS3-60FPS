"""h4.py: script builder for my simulator sim/m4 and the scenes on the memory snapshots r20 / fire (order's snap.py is only read)"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys, struct, json, subprocess, collections, random, numpy as np
sys.path.insert(0,'@BO3@/build/wf2/order'); import snap
H='@BO3@/build/wf2/attack_order4/'; HEAD=0x36fb00; TABLE=HEAD+0x2000; ROOM=0x379b00; NONEP=HEAD+0x7c; VR=0xc50d6000; MARK=0x0c0a11ed; AD=json.load(open(H+'bin/addr.json')) if os.path.exists(H+'bin/addr.json') else {}
P32=lambda *w: struct.pack('>%dI'%len(w),*[int(x)&0xffffffff for x in w]); W=lambda p: p.replace('\\','/').replace('C:/','/mnt/c/')
IMGS=['lit0','lit3','lit4','skin0','skin3','skin4','lit5','skin5']; ID={k:i for i,k in enumerate(IMGS)}
COND='COND' in os.environ; JOINED='JOINED' in os.environ; BASE=[]          # COND: the counters of the movable models (sim, attack_cond) are there in this picture: the first own report says so, and the job begins with its look at it (LS 5980)
class Script:
    def __init__(s): s.b=[]; s.want=[]; [s.M(a,b) for a,b in BASE]
    def op(s,k,a=0,b=0,d=b''): s.b.append(k.encode()+P32(a,b,len(d))+bytes(d))
    def seed(s,n,mode): s.op('G',n,mode)
    def img(s,name,data=None,points={}):
        k=ID.setdefault(name,len(ID)); s.op('P',k,0,data if data is not None else open(H+'bin/%s.bin'%name,'rb').read())
        for a,t in points.items(): s.op('B',k,a|t<<24)
    def A(s,n): s.op('A',n)
    def off(s): s.op('!')
    def load(s,name,force=0): s.op('I',ID[name],force)
    def M(s,ea,d): s.op('M',ea,0,d)
    def fill(s,ea,n,w): s.op('S',ea,n,struct.pack('>I',w))
    def L(s,ls,d): s.op('L',ls,0,d)
    def R(s,r,*w): s.op('R',r,0,P32(*(list(w)+[0]*(4-len(w)))))
    def X(s,pc,limit=200,end=None): s.op('X',pc,limit,P32(end) if end else b'')      # end: another address at which the function counts as finished
    def J(s): s.op('J')
    def run(s,order): s.op('T',order)
    def D(s,ea,n,tag=None): s.op('D',ea,n); s.want.append(('D',tag,n))
    def info(s): s.op('i'); s.want.append(('i',None,8*32))
    def log(s,clear=1): s.op('g',clear); s.want.append(('g',None,None))
    def chip(s,k,a): s.op('C',k,0,P32(*a)); s.op('E',k); s.want.append(('E',None,None))
    def compare(s,a,b): s.op('K',a,b); s.want.append(('K',None,None))
    def fresh(s): s.op('U'); [s.M(a,b) for a,b in BASE]
    def rest(s,a,b,start,stop,most,lo,hi): s.op('r',a,b,P32(start,stop,most,lo,hi))
    def keep(s,k): s.op('l',k)
def regions(name): D='@BO3@/logs/snap/%s/'%name; return [(D+'mem.bin',int(a,16),l,o) for a,l,x,o in json.load(open(D+'snap.json'))['regions']]
def go(s,regs,name='t',env={},prog='/tmp/ao4_m4',ok=(0,)):
    p=H+'run/'+name; open(p+'.reg','w',newline='\n').write(''.join('%s %x %x %x\n'%(W(f) if f!='-' else '-',a,n,o) for f,a,n,o in regs)); open(p+'.scr','wb').write(b''.join(s.b)); e=' '.join('%s=%s'%(k,v) for k,v in env.items())
    r=subprocess.run(['wsl','-e','sh','-c','cd %s && rm -f %s.out; %s %s %s.reg %s.scr %s.out'%(W(H+'run'),name,e,prog,name,name,name)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); txt=r.stdout+r.stderr[-1500:]
    if r.returncode not in ok: print('SIMULATOR ENDED WITH %d: %s'%(r.returncode,txt[:600])); sys.exit(1)
    d=open(p+'.out','rb').read(); O=[]; o=0; u=lambda n: struct.unpack_from('>%dI'%n,d,o)
    for k,t,n in s.want:
        if o>=len(d): break
        if k=='g': n=u(1)[0]; o+=4; O.append(np.frombuffer(d,'>u4',7*n,o).reshape(-1,7).astype(np.int64)); o+=28*n; continue
        if k=='K': n=u(1)[0]; o+=4; O.append(np.frombuffer(d,'>i4',4*n,o).reshape(-1,4).astype(np.int64)); o+=16*n; continue
        if k=='E':
            nd,words,jumps,calls,last=u(5); o+=20; L=[]
            for i in range(nd):
                at,ad,ty,bh,vp,nr=u(6); o+=24; rr=u(nr); o+=4*nr; nc,=u(1); o+=4; cc=u(nc); o+=4*nc; L.append((at,ad,ty,bh-(1<<32) if bh>>31 else bh,vp,rr,cc))
            O.append((L,words,jumps,calls,last)); continue
        x=d[o:o+n]; o+=n; O.append(np.frombuffer(x,'>u4').reshape(8,8).astype(np.int64) if k=='i' else x)
    return O,txt,r.returncode
class Scene:
    """one picture block of a snapshot: fd, pool, number of the picture, camera, figures"""
    def __init__(s,name,cur=False):
        m=s.m=snap.S(name); s.name=name; c=m.u(0xe0be58); s.fd=c if cur else {0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[c]; s.pool=m.u(s.fd+0xca508); s.pic=m.u(s.fd+0xca60c); s.used=m.u(s.fd+0xda268); s.org=[m.f(0x2552200+0x11c+4*i) for i in range(3)]; s.cam=m.arr(s.fd+0x85080,16).tobytes()+m.arr(s.fd+0x85100,4).tobytes(); s.regs=regions(name)+[('-',VR,0x200000,0)]; BASE[:]=([(m.u(0x20d4074)+0x40000+(s.fd&128)*1536+12,P32(1))] if COND else [])+([(0xd3ec80,open(H+'bin/ilists_d3ec80.bin','rb').read())] if JOINED else [])+([(0xd15580,open(H+'bin/tall_code_d15580.bin','rb').read()),(0x2c96300,bytes(0x9d00))] if 'TALL' in os.environ else [])
        A=m.arr(s.fd,m.u(s.fd+0xca614)//4+16).astype(np.int64); E=[]; i=0; n=m.u(s.fd+0xca614)//4
        while i<n-9:
            w,p,q=int(A[i]),int(A[i+1]),int(A[i+3]); nb=q>>16&255; fb=q>>24
            if 0<=w<0x80000 and w%128==0 and 0x30000000<=p<0x3a000000 and p%16==0 and nb and int(m.u(p+20))&0x80 and m.u(p+48)>>28==3: E.append((4*i,w,p,nb,fb)); i+=9
            else: i+=1
        s.E=E; F=[]
        for e in E:
            if F and F[-1][-1][0]+36==e[0] and 0<=e[1]-F[-1][-1][1]<=48*F[-1][-1][3]+127 and max(e[1]+48*e[3],0)-F[-1][0][1]<=0x2900: F[-1].append(e)
            else: F.append([e])
        s.F=F
    def rec(s,stage): return s.cmd(stage)[1]+0x80+0x30*stage
    def stream(s,stage): r=s.rec(stage); return s.m.u(r+8),s.pool+ROOM,s.pool+0x400000,r,0,s.pool,s.pool+HEAD,s.fd
    def notes(s,q,ready=True,F=None):
        """all figures stand in the list of the bone jobs as notes, the camera is finished"""
        F=F or s.F; n=len(F); bits=[0]*8; pool=s.pool
        for k in range(n): bits[k>>5]|=0x80000000>>(k&31)
        q.M(pool+HEAD,P32(s.pic,s.pic if ready else s.pic-2,0,n,0,0,0,0,*bits)); q.M(pool+NONEP,P32(0x20000)); q.fill(pool+TABLE,0x8000,0x20000); q.M(pool+HEAD+0x80,s.cam)
        for k,f in enumerate(F): off=f[0][1]; ln=max(e[1]+48*e[3] for e in f)-off; q.M(pool+HEAD+0x100+32*k,P32(s.fd+f[0][0],len(f),pool+ROOM+(off>>7)*144,off,ln)+struct.pack('>3f',*s.org))
    def cmd(s,stage): m,fd=s.m,s.fd; v=m.u(fd+0xda2cc); return [fd,fd+m.u(v+388)*1872+0xda2d0,v,m.u(v+1904)+48*stage,1<<16|stage<<8|stage]
    def shared(s,limit,fd=False):
        b=bytearray(s.m.arr(0x2552200,216).tobytes())
        if limit: struct.pack_into('>I',b,0x260,0x36fb00)
        if fd: struct.pack_into('>I',b,360,s.fd)
        return bytes(b)
    def limits(s,q): q.M(0x1b7e508,P32(0x36fb00)); q.M(0x2552460,P32(0x36fb00))
    def lit(s,q,prog,stage,force=0,cmd=None):
        """orders of one drawing job (like the start code of the job)"""
        q.load(prog,force); q.L(0x33100,bytes(0x500)); q.R(0,0x3fffc); q.R(1,0x3f400,0x8000); q.R(3,0x30c00); q.R(4,0x2000); q.X(0x4000+0x1c578); q.L(0x32d80,s.shared(prog in LIMITED)); q.L(0x33490,P32(0x32d80,0,0,0)); q.L(0x3f800,P32(*(cmd or s.cmd(stage)))); q.L(0x33440,P32(0x3f800,0,0,0)); q.R(0,0x3fffc); q.R(1,0x3f400,0x8000); q.R(3,0x3f800); q.R(81,0x3f800) if COND else None; q.X(0x5980,200,0x20544) if COND else q.X(0x5258); q.J()
    def bone(s,q,prog,cmd,force=0):
        """orders of one bone job"""
        q.load(prog,force); q.L(0x17680,bytes(0x2680)); q.R(0,0x3fffc); q.R(1,0x3f400,0x8000); q.R(3,0x7180); q.R(4,0x10000); q.X(0x4000+0x1638); q.L(0x17300,s.shared(prog in LIMITED,True)); q.L(0x19c50,P32(0x17300,0,0,0)); q.L(0x17180,cmd); q.L(0x19c00,P32(0x17180,0,0,0)); q.R(0,0x3fffc); q.R(1,0x3f400,0x8000); q.R(3,0x17180); q.X(0x4880); q.R(0,0x3fffc); q.R(1,0x3f400,0x8000); q.X(0x4000+0x1820); q.J()
LIMITED={'lit3','lit4','skin3','skin4','lit5','skin5','litall','skinall','littall','skintall','skinstamp'}
def command(ents,n,size,bones,data,origin,mask=(0,)*6,mark=0): c=bytearray(0xe0); c[0:8]=P32(ents,data); c[8:32]=P32(*mask); c[32:44]=struct.pack('>3f',*origin); struct.pack_into('>4H',c,44,n,1,size,bones); c[52:56]=P32(mark); return bytes(c)
PT={0x4000+0x1a7e8:1,0x4000+0x15bf0:3,0x4000+0x11218:4}       # places in r_draw_lit that are noted: loop over the surfaces, index commands of a figure, index commands at all
