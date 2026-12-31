"""clx.py: helper around fpopt's search program (fpopt/cl, compiled into /tmp/fxcl): programs in the chip's form -> seeds file, model cycles, search with the model as judge"""
import sys, struct; sys.path[:0]=['@BO3@/build/wf2/post/dz','@BO3@/build/wf2/fx']
from lib import wsl
sw=lambda x: x>>16|(x&0xffff)<<16
NSRC=lambda o: 3 if o in (4,25,31) else 0 if o in (0,18) or o>=61 else 1 if o in (1,16,17,21,22,23,24,26,27,28,29,30,34,35,57) else 2
def lst(b):
    w=[sw(x) for x in struct.unpack('>%dI'%(len(b)//4),b)]; L=[]; o=0
    while 4*o<len(w):
        x=w[4*o:4*o+4]; op=x[0]>>24&63; n=NSRC(op); K=[0]*4; num=-2; o+=1
        if n and not x[2]>>31 and any(v&3==2 for v in x[1:1+n]): K=w[4*o:4*o+4]; o+=1; num=-1
        L.append(x+K+[num&0xffffffff])
        if x[0]&1: break
    return L
def raw(L):
    b=b''
    for n,x in enumerate(L):
        w=list(x[:4]); w[0]=w[0]&~1|(n==len(L)-1); b+=struct.pack('>4I',*map(sw,w))
        if x[8]!=0xfffffffe: b+=struct.pack('>4I',*map(sw,x[4:8]))
    return b
def build(): 
    r=wsl('test -x /tmp/fxcl || (cd @BO3_WSL@/build/wf2/fpopt/cl && gcc -O2 -march=native -w -o /tmp/fxcl main.c sem.c mut.c model.c -lm)'); assert not r.strip(),r
def seeds(D,fn):
    """D = {name: (head 16 bytes, weight, [(tag, regs, bytes)])}; colour of the programs comes out of half registers (sw 0)"""
    o=struct.pack('<I',len(D))
    for n,(hd,wt,S) in D.items():
        o+=n.encode()[:99].ljust(100,b'\0')+hd+bytes(16)+struct.pack('<3I',0,int(1000*wt),len(S))
        for t,r,b in S: L=lst(b); o+=struct.pack('<3I',t,r,len(L))+b''.join(struct.pack('<9I',*x) for x in L)
    open('@BO3@/build/wf2/post/dz/cl/'+fn,'wb').write(o)
def read(fn):
    d=open('@BO3@/build/wf2/post/dz/cl/'+fn,'rb').read(); n,=struct.unpack_from('<I',d); o=4; R={}
    for _ in range(n):
        nm=d[o:o+100].split(b'\0')[0].decode(); hd=d[o+100:o+116]; o+=120; m,=struct.unpack_from('<I',d,o); o+=4; Q=[]
        for _ in range(m):
            tag,rg,k,_,cnt,mod=struct.unpack_from('<3If2I',d,o); o+=24; L=[list(struct.unpack_from('<9I',d,o+36*i)) for i in range(k)]; o+=36*k; Q.append((mod/8,tag,rg,raw(L)))
        R[nm]=Q
    return R
def model(D,fn='m.bin'):
    build(); seeds(D,fn); return wsl('cd @BO3_WSL@/build/wf2/post/dz/cl && WHY=1 /tmp/fxcl %s model'%fn)
def search(D,secs,fn='s.bin',np=3,seed=1):
    build(); seeds(D,fn); r=wsl('cd @BO3_WSL@/build/wf2/post/dz/cl && WHY=1 /tmp/fxcl %s offline %g %d %s.out %d'%(fn,secs,seed,fn,np)); return r,read(fn+'.out')
