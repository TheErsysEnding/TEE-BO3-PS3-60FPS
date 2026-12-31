"""t1.py: my interpreter against the translated programs of order (/tmp/order_litg): one drawing job of the original form, all written memory compared; then what the job needs of a clean local store"""
import sys; from h4 import *
name=sys.argv[1]; st=int(sys.argv[2]); sc=Scene(name); m=sc.m; N=0x60000
def mine(prog,mode,seed=1,clean=True):
    q=Script(); q.seed(seed,mode); q.img(prog,points=PT); 
    if prog in LIMITED: sc.limits(q)
    q.A(0)
    if clean: q.L(0,bytes(0x40000))
    sc.lit(q,prog,st); q.run(0); q.D(sc.pool+sc.used,N); q.D(sc.fd+0xda260,16); q.info(); q.log(); O,t,rc=go(q,sc.regs,'t1'); return O,t
import time; t0=time.time(); (a,ua,ia,la),t=mine('lit0',0); print('%.1f s'%(time.time()-t0),t.strip()[-300:],'instructions',ia[0][0],'transfers',ia[0][1],'open at the end',ia[0][4],'command memory +%x'%(struct.unpack('>4I',ua)[2]-sc.used),'surfaces with bones',(la[:,2]==1).sum(),'draws',(la[:,2]==4).sum())
for md,sd,cl in ((1,2,1),(2,3,1),(0,1,0),(2,7,0)): (b,ub,ib,lb),t=mine('lit0',md,sd,cl); print('mode',md,'clean local store',cl,'same memory:',b==a,ub==ua,'open',ib[0][4],t.strip()[-200:])
import litjob, simlib
sys.modules['simlib'].__dict__['W']=simlib.W
s=simlib.Script(); s.L(0,bytes(0x40000)); s.L(0x4000,open(H+'bin/lit0.bin','rb').read()); litjob.start(s,m,sc.cmd(st)); s.D(sc.pool+sc.used,N); s.D(sc.fd+0xda260,16)
p=H+'run/ref'; open(p+'.reg','w',newline='\n').write(''.join('%s %x %x %x\n'%(W(f) if f!='-' else '-',x,n,o) for f,x,n,o in sc.regs)); open(p+'.scr','wb').write(s.b)
r=subprocess.run(['wsl','-e','sh','-c','cd %s && /tmp/order_litg ref.reg ref.scr ref.out'%W(H+'run')],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); print(r.stdout[-300:],r.returncode); d=open(p+'.out','rb').read(); c=d[-N-16:-16]; A=np.frombuffer(a,'>u4'); C=np.frombuffer(c,'>u4'); i=np.nonzero(A!=C)[0]; print('against the translated program: words different',len(i),'of',len(A),[(hex(4*int(k)),'%08x %08x'%(A[k],C[k])) for k in i[:8]])
if len(i): dA=(A[i].astype(np.int64)-C[i].astype(np.int64)); print('biggest difference as whole numbers',np.abs(dA).max(),'median',np.median(np.abs(dA)))
