"""whole.py snap(r20|fire): the complete chain on a memory copy of the running game with the finished job programs: all figures noted -> extra job of r_model_skin -> r_draw_lit of the lit step.
Then the chip's view of both command streams (version 19 / mine) is compared: every command the same, every figure draw has the same triangles in the same order, only fewer."""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); ARG=sys.argv[1:]
import skinjob, litjob; from skinjob import *; from litjob import *; from tric import fifo
PROG='skin'; import os
if os.environ.get('ORDER'): PROG='oskin'; skinjob.IMG['oskin']='@BO3@/build/wf2/attack_order_b/part/out/r_model_skin.bin'       # order's culling program for comparison (skin.S is the same)
if os.environ.get('LIVE'):                                              # the finished files of part/live (addresses of the running game, counters on)
    skinjob.IMG['sklive']=H+'part/live/r_model_skin.bin'; PROG='sklive'; CULLEA=0xd66200; LV=0x2c9e080
if os.environ.get('FINAL'):                                             # the programs of the complete test build (part/patchtest.py)
    skinjob.IMG['skfin']=H+'patchtest/skfin.bin'; PROG='skfin'; CULLEA=int(json.load(open(H+'patchtest/out.parts.json'))['figlists_figlists']['sym']['cull_prog'],16)
name=ARG[0]; m=snap.S(name); cur=m.u(0xe0be58); fd={0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[cur]; pool=m.u(fd+0xca508); pic=m.u(fd+0xca60c); A,used=groups(m,fd); org=[m.f(0x2552200+0x11c+4*i) for i in range(3)]
E=[]; i=0
while i<used//4-9:
    w=int(A[i]); p=int(A[i+1]); nb=int(A[i+3])>>16&255; fb=int(A[i+3])>>24
    if 0<=w<0x80000 and w%128==0 and 0x30000000<=p<0x3a000000 and p%16==0 and nb and int(m.u(p+20))&0x80 and m.u(p+48)>>28==3: E.append((4*i,w,p,nb,fb)); i+=9
    else: i+=1
F=[]
for e in E:
    if F and F[-1][-1][0]+36==e[0] and 0<=e[1]-F[-1][-1][1]<=48*F[-1][-1][3]+127 and max(e[1]+48*e[3],0)-F[-1][0][1]<=0x2900: F[-1].append(e)
    else: F.append([e])
cull=open('@BO3@/build/wf2/order/cull/cull.bin' if PROG=='oskin' else H+{'sklive':'part/live/cull.bin','skfin':'patchtest/cull.bin'}.get(PROG,'cull/cull.bin'),'rb').read(); cull+=bytes(-len(cull)%16); u0=m.u(fd+0xda268); s=simlib.Script(); load(s,PROG); s.M(CULLEA,cull); m2=M2(m,fd)
n=len(F); bits=[0]*8
for k in range(n): bits[k>>5]|=0x80000000>>(k&31)
s.M(pool+HEAD,simlib.P32(pic,pic,0,n,0,0,0,0,*bits)); s.M(pool+TABLE,simlib.P32(0x20000)*0x2000); s.M(pool+HEAD+0x80,m.arr(fd+0x85080,16).tobytes()+m.arr(fd+0x85100,4).tobytes())
for k,f in enumerate(F):
    off=f[0][1]; ln=max(e[1]+48*e[3] for e in f)-off; s.M(pool+HEAD+0x100+32*k,simlib.P32(fd+f[0][0],len(f),pool+ROOM+(off>>7)*144,off,ln)+struct.pack('>3f',*org))
job(s,m2,command(CULLEA,0,16,1,CULLEA,(0,0,0),mark=MARK)); s.D(pool+HEAD,0x100); s.D(pool+TABLE,0x8000); s.D(pool+u0,0x40000); s.D(fd+0xda260,16); s.D(0x2c9e080,48)
O=run(PROG,name,s); X=[o[2] for o in O if o[0]=='X'][1]; D=[o[2] for o in O if o[0]=='D']; u1=struct.unpack('>4I',D[3])[2]; h=struct.unpack('>5I',D[0][:20]); print('figures',n,'line',h,'extra job %d cycles = %.2f ms, %d transfers, %d KB; command memory +%x'%(X[2],X[2]/3.192e6,X[6],X[7]>>10,u1-u0)); print('counters',struct.unpack('>12I',D[4])); assert h==(pic,pic,0,n,n)
import hashlib; print('checksum of table and lists',hashlib.sha1(D[1]+D[2]).hexdigest()[:16])
if 'lists' in ARG: sys.exit()
def after(s):
    s.M(pool+HEAD,D[0]); s.M(pool+TABLE,D[1]); s.M(pool+u0,D[2]); s.M(fd+0xda260,D[3])
lists=np.frombuffer(D[2],'>u4'); tab=np.frombuffer(D[1],'>u4')
stage=int(ARG[1]) if len(ARG)>1 else 2; Xa,ma,ba,na=runlit(m,name,litjob.REF,fd,stage); cmd=cmdwords(m,fd,stage)
s=simlib.Script(); s.L(0,bytes(0x40000)); s.L(0x4000,open(litjob.IMG[litjob.NEW],'rb').read()); after(s); litjob.limw(s,litjob.NEW); litjob.start(s,litjob.lim(m2,litjob.NEW),cmd); s.D(pool+u1,0x40000); s.D(fd+0xda260,16)
O,txt,rc=simlib.run(litjob.NEW,setup(name),s,'j_litn',dict(SECS=60)); assert rc==0,txt[-2000:]; mb=np.frombuffer(O[-2][2],'>u4'); bb=pool+u1; nb=struct.unpack('>4I',O[-1][2])[2]-u1; Xb=[o[2] for o in O if o[0]=='X'][-1]
def ends(txt,ba,n):
    import re
    return max(int(x[0],16)+int(x[1],16) for x in re.findall(r'dma 20 ls \w+ ea (\w+) n (\w+)',txt) if ba<=int(x[0],16)<ba+n)
if len(ARG)>2:                                                       # address where the job goes on in the first piece of the list (nothing new was taken): dump that place of both runs
    ba=int(ARG[2],16); s=simlib.Script(); s.L(0,bytes(0x40000)); s.L(0x4000,open(litjob.IMG[litjob.REF],'rb').read()); litjob.start(s,m,cmd); s.D(ba,int(ARG[3],16)); O,txt,rc=simlib.run(litjob.REF,setup(name),s,'j_l',dict(SECS=60,LOG='1')); ea=ends(txt,ba,int(ARG[3],16)); ma=np.frombuffer(O[-1][2],'>u4')[:(ea-ba)//4]
    s=simlib.Script(); s.L(0,bytes(0x40000)); s.L(0x4000,open(litjob.IMG[litjob.NEW],'rb').read()); after(s); litjob.limw(s,litjob.NEW); litjob.start(s,litjob.lim(m2,litjob.NEW),cmd); s.D(ba,int(ARG[3],16)); O,txt,rc=simlib.run(litjob.NEW,setup(name),s,'j_l',dict(SECS=60,LOG='1')); eb=ends(txt,ba,int(ARG[3],16)); mb=np.frombuffer(O[-1][2],'>u4')[:(eb-ba)//4]; bb=ba; print('the job goes on in its first piece: %x, version 19 up to %x, mine up to %x'%(ba,ea,eb))
print('drawing job: version 19 %d cycles, mine %d; command memory %x / %x + lists %x'%(Xa[2],Xb[2],na,nb,u1-u0))
def rdA(a):
    if ba<=a<ba+4*len(ma): return int(ma[(a-ba)//4])
    return m.u(a)
def rdB(a):
    if bb<=a<bb+4*len(mb): return int(mb[(a-bb)//4])
    if pool+u0<=a<pool+u1: return int(lists[(a-pool-u0)//4])
    if pool+TABLE<=a<pool+TABLE+0x8000: return int(tab[(a-pool-TABLE)//4])
    return m.u(a)
def flat(rd,a,lo,hi):
    """the commands as the chip gets them, calls followed; every index draw becomes ('draw', type, address, ranges)"""
    O=[]; back=None; cur=None; addr=(0,0); cost=collections.Counter()
    while 1:
        if back is None and a==hi: return O,cost
        if cost['words']>400000: print('no end: %x, last commands'%a,O[-3:],'first',O[:4],'from %x to %x'%(lo,hi)); sys.exit(1)
        x=rd(a); cost['words']+=1
        if x&0xe0000003==0x20000000:
            t=0x30000000+(x&0x1ffffffc)
            if t==a: assert back is None; cost['waits']+=1; O.append(('wait',0)); a+=4; continue      # the chip waits here until the word is taken away, then it goes on behind it
            if back is None and not lo<=t<hi: return O,cost
            a=t; cost['jumps']+=1; continue
        if x&3==2: assert back is None; back=a+4; a=0x30000000+(x&0x1ffffffc); cost['calls']+=1; continue
        if x==0x20000: assert back is not None; a=back; back=None; continue
        n=x>>18&0x7ff; me=x&0x1ffc; ni=x>>30&1; V=[rd(a+4+4*k) for k in range(n)]; a+=4+4*n; cost['words']+=n
        for k,v in enumerate(V):
            r=me if ni else me+4*k
            if r==0x181c: addr=(v,addr[1])
            elif r==0x1820: addr=(addr[0],v)
            elif r==0x1808:
                if v: cur=[]
                else: O.append(('draw',addr,cur)); cur=None
            elif r==0x1824: cur.append((v&0xffffff,(v>>24)+1))
            elif r==0x1714: O.append((r,v))
            else: O.append((r,v))
def indices(rd16,ad,R):
    b=(0x30000000 if ad[1]&1 else 0xc0000000)+ad[0]; return np.concatenate([rd16(b+2*f,c) for f,c in R])
def r16A(a,n): return m.arr(a,n,'>u2').astype(np.int64)
def r16B(a,n):
    if pool+u0<=a<pool+u1: return np.frombuffer(D[2],'>u2',n,a-pool-u0).astype(np.int64)
    return m.arr(a,n,'>u2').astype(np.int64)
SA,ca=flat(rdA,ba,ba,ba+4*len(ma)); SB,cb=flat(rdB,bb,bb,bb+4*len(mb)); print('words for the chip: version 19',dict(ca),'mine',dict(cb))
i=j=0; tot=collections.Counter()
while i<len(SA):
    a=SA[i]
    if a==(0x1714,0) and SA[i+1][0]=='draw' and (j>=len(SB) or SB[j]!=a):       # nothing left of this draw: also the word "empty the corner memory" in front of it is missing
        tot['draws']+=1; tot['draws gone']+=1; q=sum(c for f,c in SA[i+1][2]); tot['triangles']+=q//3; tot['corners before']+=fifo(indices(r16A,SA[i+1][1],SA[i+1][2])); i+=2; continue
    if a[0]!='draw': assert SB[j]==a,(i,j,a,SB[j]); i+=1; j+=1; continue
    b=SB[j]; tot['draws']+=1; t=sum(c for f,c in a[2])//3; tot['triangles']+=t; assert b[0]=='draw'
    if b[1:]==a[1:]: tot['draws the same']+=1; tot['triangles after']+=t; i+=1; j+=1; continue
    o=indices(r16A,a[1],a[2]).reshape(-1,3).tolist(); q=indices(r16B,b[1],b[2]).reshape(-1,3).tolist(); p=0
    for x in q:
        while o[p]!=x: p+=1
        p+=1
    tot['draws with a shorter list']+=1; tot['triangles after']+=len(q); tot['corners before']+=fifo(np.array(o).reshape(-1)); tot['corners after']+=fifo(np.array(q).reshape(-1)); i+=1; j+=1
assert j==len(SB),(j,len(SB)); print(dict(tot))
