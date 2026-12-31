"""cmp.py rec out.bin: walks the recorded picture and the same picture with the lists of flat.c, and compares at every draw, clear, report, condition, program change the whole state
(16384 command registers, 512 constants, 512 program words of the vertex unit) and the command itself.  Prints words, calls, jumps of both.  Third word off: a useless 'condition off' may be missing"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
import frame
rec,out=sys.argv[1:3]; m=Mem(rec); new=open(out,'rb').read(); POOL=0x384d6500
class Over:
    def __init__(s): s.base=m.base; s.h=m.h; s.d=m.d; s.R=m.R
    def u(s,a):
        if POOL<=a and a+4<=POOL+len(new): return struct.unpack_from('>I',new,a-POOL)[0]
        return m.u(a)
    def b(s,a,n):
        if POOL<=a and a+n<=POOL+len(new): return new[a-POOL:a-POOL+n]
        return m.b(a,n)
EVENT={0x1808,0x1d94,0x1800,0x1e98,0x17c8,0x110,0x8e4,0x1fd8,0x1710,0x1824,0x1814,0x1a8}
def events(M,start,cnt):
    S=np.zeros(16384+4096,np.uint32); pp=0; a=start; ret=None; u=M.u; n=0
    while True:
        n+=1; w=u(a)
        if w is None or n>6000000: yield ('end',hex(a)),S; return
        if w&0xe0000003==0x20000000 or w&3==1:
            t=M.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc); cnt['jumps']+=1
            if t==a: yield ('wait',),S; return
            a=t; continue
        if w&3==2: cnt['calls']+=1; ret=a+4; a=M.base+(w&0x1ffffffc); cnt['words']+=1; continue
        if w==0x20000: cnt['words']+=1; a=ret; continue
        k=w>>18&0x7ff; cnt['words']+=1+k
        if not k: a+=4; continue
        V=struct.unpack('>%dI'%k,M.b(a+4,4*k)); me=w&0xfffc; ni=w>>30&1; a+=4+4*k; cnt['commands']+=1
        if me==0x1efc and not ni: i=V[0]; S[16384+4*i:16384+4*i+k-1]=V[1:]; continue
        if me==0x1e9c:
            pp=V[0]
            if k>1: S[0x1ea0>>2]=V[1]
            continue
        if 0xb80<=me<0xc00: S[18432+4*pp:18432+4*pp+k]=V; pp+=k//4; continue
        if me in EVENT: yield (me,ni,V),S
        if ni: S[me>>2]=V[-1]
        else: S[me>>2:(me>>2)+k]=V
PASS={0x8e4,0x1710}
def norm(G):
    """a 'condition off' (1e98 01000000) moves to the next command that a condition matters for; if this is the next condition, it is gone (word off behind the command line)"""
    held=None
    for e,S in G:
        S[0x1e98>>2]=0
        if e[0]==0x1e98 and e[2]==(0x01000000,): held=e; continue
        if held and e[0] not in PASS:
            if e[0]!=0x1e98: yield held,S
            held=None
        yield e,S
H=starts(m)[0]; c1,c2=collections.Counter(),collections.Counter(); n=bad=0; kinds=collections.Counter()
NO=norm if 'off' in sys.argv else (lambda g:g)
for (e1,s1),(e2,s2) in zip(NO(events(m,H,c1)),NO(events(Over(),H,c2))):
    n+=1; kinds[e1[0]]+=1
    if e1!=e2 or not np.array_equal(s1,s2):
        bad+=1; print('DIFFERENT',n,str(e1)[:90],str(e2)[:90],[hex(4*int(x)) for x in np.nonzero(s1!=s2)[0][:8]])
        if bad>6: break
print(rec,out,'compared',n,'commands with an effect,',bad,'different;',{('%x'%k if isinstance(k,int) else k):v for k,v in kinds.items()}); print('  before',dict(c1)); print('  after ',dict(c2))
