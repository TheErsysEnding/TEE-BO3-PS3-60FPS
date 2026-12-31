"""simlib.py: script builder for sim/jobsim.c and reader of its answers"""
import struct, subprocess, os, json, numpy as np
P32=lambda *w: struct.pack('>%dI'%len(w),*[x&0xffffffff for x in w])
W=lambda p: p.replace('\\','/').replace('C:/','/mnt/c/')
class Script:
    def __init__(s): s.b=bytearray(); s.want=[]
    def _k(s,c): s.b+=b'\0'+P32(ord(c))
    def M(s,ea,d): s._k('M'); s.b+=P32(ea,len(d))+bytes(d)
    def L(s,ls,d): s._k('L'); s.b+=P32(ls,len(d))+bytes(d)
    def R(s,r,*w): w=list(w)+[0]*(4-len(w)); s._k('R'); s.b+=P32(r,*w)
    def X(s,pc,tag=None,limit=0): s._k('X'); s.b+=P32(pc,limit); s.want.append(('X',tag,32))
    def D(s,ea,n,tag=None): s._k('D'); s.b+=P32(ea,n); s.want.append(('D',tag,n))
    def d(s,ls,n,tag=None): s._k('d'); s.b+=P32(ls,n); s.want.append(('d',tag,n))
    def r(s,k,tag=None): s._k('r'); s.b+=P32(k); s.want.append(('r',tag,16))
def regions(kind,name):
    """list of (file, ea, len, off) of a recording"""
    D='@BO3@/logs/snap/%s/'%name
    if kind=='snap': return [(D+'mem.bin',int(a,16),l,o) for a,l,x,o in json.load(open(D+'snap.json'))['regions']]
    h=open(D+'frame.cmd','rb').read(4096); import rd; m=rd.M(D+'frame.cmd') if hasattr(rd,'M') else None
    return [(D+'frame.cmd',r[0],r[1],r[3]) for r in m.R]
def run(prog,regs,s,name='t',env={}):
    H='@BO3@/build/wf2/attack_order_b/chain/sim/'; open(H+name+'.reg','w',newline='\n').write(''.join('%s %x %x %x\n'%(W(f) if f!='-' else '-',a,n,o) for f,a,n,o in regs)); open(H+name+'.scr','wb').write(s.b)
    e=' '.join('%s=%s'%(k,v) for k,v in env.items())
    r=subprocess.run(['wsl','-e','sh','-c','cd %s && %s /tmp/aobc_%s %s.reg %s.scr %s.out'%(W(H),e,prog,name,name,name)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
    if not os.path.exists(H+name+'.out'): print(r.stdout[-3000:],r.stderr[-3000:],r.returncode)
    d=open(H+name+'.out','rb').read(); O=[]; p=0
    for k,t,n in s.want:
        if p+n>len(d): break
        x=d[p:p+n]; p+=n; O.append((k,t,struct.unpack('>8I',x) if k=='X' else x))
    return O,r.stdout[-6000:]+r.stderr[-2000:],r.returncode
