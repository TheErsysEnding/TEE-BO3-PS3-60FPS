"""snapcheck.py: the late job (late.bin) on the recorded memory of the running game (r20, r20c, fire; both picture blocks), real records and heads.
Every list is walked twice (old head, new head) from an unknown state up to the jump back into the main stream; at every command with an effect the command and the whole state must be the same."""
import json,struct,mmap,sys,collections,subprocess,os
import numpy as np
OUT='@BO3@/build/wf2/mem/flat/late/'; KIND=[23,24,25,26,27,28,30,13,29,0,1,2,7,8,9,17,14,19]
class Snap:
    def __init__(s,r):
        p='@BO3@/logs/snap/%s/'%r; s.R=[]; F={}
        for a,n,f,o in json.load(open(p+'snap.json'))['regions']:
            f=os.path.normpath(os.path.join(p,f)); 
            if f not in F: h=open(f,'rb'); F[f]=mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ)
            s.R.append((int(a,16),n,F[f],o))
    def b(s,a,n):
        for x,l,f,o in s.R:
            if x<=a and a+n<=x+l: return f[o+a-x:o+a-x+n]
        return None
    def u(s,a): q=s.b(a,4); return struct.unpack('>I',q)[0] if q else None
EVENT={0x1808,0x1d94,0x1800,0x1e98,0x17c8,0x110,0x8e4,0x1fd8,0x1710,0x1824,0x1814,0x1a8}; PASS={0x8e4,0x1710}
def events(u,b,start,stop,cnt,touch=None):
    S=np.full(16384+4096,0x5a5a5a5a,np.uint32); pp=0; a=start; ret=None; n=0; un=np.arange(16384+4096,dtype=np.uint32)*2654435761 & 0xffffffff; S=un.astype(np.uint32)
    while True:
        if a==stop: yield ('back',),S; return
        n+=1; w=u(a)
        if touch is not None: touch.add(a>>14)
        if w is None or n>4000000: yield ('end',hex(a)),S; return
        if w&0xe0000003==0x20000000:
            t=0x30000000+(w&0x1ffffffc); cnt['jumps']+=1
            if t==stop: yield ('back',),S; return
            if t==a: yield ('wait',),S; return
            a=t; continue
        if w&3==2: cnt['calls']+=1; ret=a+4; a=0x30000000+(w&0x1ffffffc); cnt['words']+=1; continue
        if w==0x20000: cnt['words']+=1; a=ret; continue
        k=w>>18&0x7ff; cnt['words']+=1+k
        if not k: a+=4; continue
        V=struct.unpack('>%dI'%k,b(a+4,4*k)); me=w&0xfffc; ni=w>>30&1; a+=4+4*k; cnt['commands']+=1
        if me==0x1efc and not ni: i=V[0]; S[16384+4*i:16384+4*i+k-1]=V[1:]; continue
        if me==0x1e9c:
            pp=V[0]
            if k>1: S[0x1ea0>>2]=V[1]
            continue
        if 0xb80<=me<0xc00: S[18432+4*pp:18432+4*pp+k]=V; pp+=k//4; continue
        if me in EVENT: yield (me,ni,V),S
        if ni: S[me>>2]=V[-1]
        else: S[me>>2:(me>>2)+k]=V
def norm(G):
    held=None
    for e,S in G:
        S[0x1e98>>2]=0
        if e[0]==0x1e98 and e[2]==(0x01000000,): held=e; continue
        if held and e[0] not in PASS:
            if e[0]!=0x1e98: yield held,S
            held=None
        yield e,S
total=0
for r in (sys.argv[1:] or ['r20','r20c','fire']):
    m=Snap(r); 
    for fd in (0x1997400,0x1a8ac80):
        pool,num,used=m.u(fd+0xca508),m.u(fd+0xca60c),m.u(fd+0xda268); L=[]
        for k in KIND:
            f=m.u(fd+0xda2d0+4*k); h=m.u(fd+0xda2d0+0x94+0x30*k)
            if f==1 and h and m.u(h) is not None: L.append((k,h,m.u(h)==(0x20000000|(h+0x80-0x30000000)) and m.u(h+4)==0 and m.u(h+8)==fd and m.u(h+12)==num))
        fin=[x for x in L if x[2]]; print('%s fd %x pool %x picture %x counter %x: %d lists, %d finished'%(r,fd,pool or 0,num or 0,used or 0,len(L),len(fin)))
        if not fin: continue
        # what the lists touch outside the command memory
        T=set(); 
        for k,h,_ in fin:
            for e,S in events(m.u,m.b,h,h+0x14,collections.Counter(),T): pass
        A=sorted({x<<14 for x in T if not pool<=x<<14<pool+0x400000}); P=OUT+'snap_in.bin'
        with open(P,'wb') as g:
            def put(a,n):
                q=m.b(a,n)
                if q is None: q=b''.join(m.b(a+i,0x1000) or bytes(0x1000) for i in range(0,n,0x1000))
                g.write(struct.pack('>2I',a,n)+q)
            put(fd,0xf3880); put(pool&~0xfff,0x3a0000)
            for a in A: put(a,0x4000)
        o=subprocess.run(['wsl','-e','sh','-c','cd @BO3_WSL@/build/wf2/mem/flat/late && ./lsim snap_in.bin snap_out.bin %x %x late.bin snap=1 fd=0x%x %s'%(pool,used,fd,os.environ.get('LOPT',''))],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
        print('   '+'\n   '.join(l[:210] for l in o.splitlines() if not l.startswith('counters')))
        new=open(OUT+'snap_out.bin','rb').read()
        def nb(a,n): return new[a-pool:a-pool+n] if pool<=a and a+n<=pool+len(new) else m.b(a,n)
        def nu(a): q=nb(a,4); return struct.unpack('>I',q)[0] if q else None
        for k,h,_ in fin:
            c1,c2=collections.Counter(),collections.Counter(); bad=n=0
            for (e1,s1),(e2,s2) in zip(norm(events(m.u,m.b,h,h+0x14,c1)),norm(events(nu,nb,h,h+0x14,c2))):
                n+=1
                if e1!=e2 or not np.array_equal(s1,s2):
                    bad+=1
                    if bad<4: print('      DIFFERENT list',k,n,str(e1)[:90],str(e2)[:90],[hex(4*int(x)) for x in np.nonzero(s1!=s2)[0][:8]])
            total+=bad; print('   list %2d %s: %6d commands with an effect, %d different, words %6d -> %6d, calls %3d -> %3d, jumps %3d -> %3d'%(k,'new' if nu(h)!=m.u(h) else 'old',n,bad,c1['words'],c2['words'],c1['calls'],c2['calls'],c1['jumps'],c2['jumps']))
        for f in ('snap_in.bin','snap_out.bin'): os.remove(OUT+f)
print('different altogether',total)
