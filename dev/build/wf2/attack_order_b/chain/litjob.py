"""litjob.py snap(r20|fire) prev|cur stage: runs the whole job program r_draw_lit (translated) for one step on a memory copy of the running game, version 19 and my changed one, and compares the written chip commands"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); ARG=sys.argv[1:]
import snap, simlib, struct, json, numpy as np, collections
CRT=0x4000+0x1c468
def cmdwords(m,fd,stage):
    v=m.u(fd+0xda2cc); r20=m.u(m.u(v+1908)+4200); r21=r20+m.u(v+388)*1872+0xda2d0; r19=m.u(v+1904)+48*stage; print('view %x, fd %x, list table %x -> %x: %s'%(v,r20,m.u(v+1904),r19,' '.join('%08x'%m.u(r19+4*i) for i in range(12)))); assert r20==fd
    return [r20,r21,v,r19,0<<24|1<<16|stage<<8|stage]
def start(s,m,cmd,main=0x5258,arena=(0x1c578,0x30c00,0x2000),info=(0x2f490,0x32d80),cmdp=0x2f440):
    """does what the start code of a job does (without the parts that talk to the job manager): work memory, copy of the shared table, command, then main"""
    s.R(0,0x3fffc); s.R(1,0x3f400,0x8000); s.R(3,arena[1]); s.R(4,arena[2]); s.X(0x4000+arena[0]); s.L(info[1],m.arr(0x2552200,216).tobytes()); s.L(info[0]+0x4000,simlib.P32(info[1],0,0,0))
    s.L(0x3f800,simlib.P32(*cmd)); s.L(cmdp+0x4000,simlib.P32(0x3f800,0,0,0)); s.R(0,0x3fffc); s.R(1,0x3f400,0x8000); s.R(3,0x3f800); s.X(main,None,30)
def setup(name): return [(p,a,l,o) for p,a,l,o in simlib.regions('snap',name)]
def follow(rd,a,lo,hi,calls=False):
    """what the chip gets from address a on: list of (address, method word, values); jumps are followed, calls too if wanted; ends at a jump out of [lo, hi)"""
    O=[]; back=None
    while 1:
        x=rd(a)
        if x is None: O.append((a,'outside',())); return O
        if x&0xe0000003==0x20000000:
            t=0x30000000+(x&0x1ffffffc)
            if back is None and not lo<=t<hi: O.append((a,'jump',(t,))); return O
            a=t; continue
        if x&3==2:
            t=0x30000000+(x&0x1ffffffc)
            if calls and back is None: back=a+4; a=t; continue
            O.append((a,'call',(t,))); a+=4; continue
        if x==0x20000:
            if back is None: O.append((a,'return',())); return O
            a=back; back=None; continue
        n=x>>18&0x7ff
        if x==0: O.append((a,0,())); a+=4; continue
        O.append((a,x,tuple(rd(a+4+4*k) for k in range(n)))); a+=4+4*n
HEAD=0x36fb00; TABLE=HEAD+0x2000; IMG={'lit19':'@BO3@/build/spe/new/r_draw_lit.bin','litn':'@BO3@/build/wf2/attack_order_b/part/out/r_draw_lit.bin'}
import os; REF,NEW='lit19','litn'
if os.environ.get('FINAL'): REF,NEW='litg','litf'; IMG.update({k:'@BO3@/build/wf2/attack_order_b/patchtest/%s.bin'%k for k in ('litg','litf')})   # job programs out of the complete test build (part/patchtest.py): litg = the lead's newest build without my part, litf = with it
class Limit:
    """memory copy with the lower end of the command memory of the finished patch (36fb00) in the shared table"""
    def __init__(s,m): s.m=m; s.t=m.arr(0x2552200,216).copy(); s.t[0x98]=0x36fb00
    def arr(s,a,n,t='>u4'): return s.t if a==0x2552200 else s.m.arr(a,n,t)
    def u(s,a): return s.m.u(a)
def lim(m,ver): return Limit(m) if ver=='litf' else m
def limw(s,ver):
    if ver=='litf': s.M(0x1b7e508,simlib.P32(0x36fb00)); s.M(0x2552460,simlib.P32(0x36fb00))
def runlit(m,name,ver,fd,stage,extra=lambda s:None,dump=0x40000,quiet=True):
    cmd=cmdwords(m,fd,stage); pool=m.u(fd+0xca508); used=m.u(fd+0xda268); s=simlib.Script(); s.L(0,bytes(0x40000)); s.L(0x4000,open(IMG[ver],'rb').read()); extra(s); limw(s,ver); start(s,lim(m,ver),cmd); s.D(pool+used,dump); s.D(fd+0xda260,16)
    O,txt,rc=simlib.run(ver,setup(name),s,'j_'+ver,dict(SECS=60)); assert rc==0 and O[-1][0]=='D',txt[-2000:]; X=[o[2] for o in O if o[0]=='X'][-1]; mem=np.frombuffer(O[-2][2],'>u4'); base=pool+used
    return X,mem,base,struct.unpack('>4I',O[-1][2])[2]-used
if __name__=='__main__':
    name,which,stage=ARG[0],ARG[1],int(ARG[2]); m=snap.S(name); cur=m.u(0xe0be58); fd=cur if which=='cur' else {0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[cur]
    pool=m.u(fd+0xca508); pic=m.u(fd+0xca60c); R=[]
    cam=m.arr(fd+0x85080,16).tobytes()+m.arr(fd+0x85100,4).tobytes(); line=lambda *w: (lambda s: (s.M(pool+HEAD,simlib.P32(*w)),s.M(pool+HEAD+0x80,cam)))
    for ver,ex in ((REF,lambda s:None),(NEW,line(pic,pic-2,0)),(NEW,line(pic,pic,0)),(NEW,line(pic-2,pic,0)),(NEW,line(pic,pic,2)),(NEW,lambda s:(line(pic,pic,0)(s),s.M(pool+HEAD+0x80+0x4c,b'\1'))),(NEW,lambda s:(line(pic,pic,0)(s),s.M(pool+HEAD+0x80+4,b'\1')))):
        X,mem,base,n=runlit(m,name,ver,fd,stage,ex); rd=lambda a: int(mem[(a-base)//4]) if base<=a<base+4*len(mem) else None; S=follow(rd,base,base,base+4*len(mem)); R.append(S)
        c=[v[0] for a,x,v in S if x=='call']; print('%-5s %8d cycles %5d transfers, memory %x, %d commands, %d calls, %d of them into the table'%(ver,X[2],X[6],n,len(S),len(c),sum(pool+TABLE<=v<pool+TABLE+0x8000 for v in c)))
    strip=lambda S: [(x,v) for a,x,v in S if x not in ('jump',0)]          # 0 = empty word (the game fills up to a multiple of 16 bytes)
    same=[strip(R[0])==strip(R[k]) for k in (1,3,4,5,6)]; print('without a finished list (camera missing, list of another picture, too many notes, other eye, other matrix) the same commands as version 19:',same); assert all(same)
    A,B=strip(R[0]),strip(R[2]); i=j=nr=0; tris=0; slots=collections.Counter()
    while j<len(B):
        x,v=B[j]
        if x=='call' and pool+TABLE<=v[0]<pool+TABLE+0x8000:
            slots[(v[0]-pool-TABLE)>>2]+=1; assert A[i]==(0x41714,(0,)) and A[i+1][0]==0x8181c and A[i+2]==(0x41808,(5,)); i+=3; k=0
            while A[i][0]&0xffff==0x1824: k+=sum((q>>24)+1 for q in A[i][1]); i+=1
            assert A[i]==(0x41808,(0,)),A[i]; i+=1; j+=1; nr+=1; tris+=k//3; continue
        assert A[i]==B[j],(i,j,A[i],B[j]); i+=1; j+=1
    assert i==len(A); print('with a finished list:',nr,'figure draws (%d triangles) became one call each, all other commands are the same; places used twice: %d'%(tris,sum(c>1 for c in slots.values())))
