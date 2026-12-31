"""calls.py rec: what is called in the command stream, per step: blocks with a vertex program (words of the program), bone matrices, state; loads of the program that is in the chip already; writes of 8e4 that change nothing"""
import sys, collections, hashlib; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; depth=0; blk=None; cur={}
S=collections.defaultdict(collections.Counter); VP=collections.defaultdict(dict); last=None; fp=None; ex=0
def finish():
    global last
    k='+'.join(sorted(blk['k'])) or 'empty'; c=S[st]; c['call '+k]+=1; c['words '+k]+=blk['n']
    if 'program' in blk['k']:
        d=hashlib.md5(blk['p']).hexdigest(); VP[st][d]=blk['i']; c['same program again']+= d==last; last=d; c['instructions loaded']+=blk['i']
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    if me==0x20001: blk={'k':set(),'n':0,'p':b'','i':0,'at':V[0],'e':None}; continue
    k=me&0xffff; r=me&0x1ffff
    if blk is not None:
        # inside of a call as long as the addresses go on from its start
        if blk['e'] is None: blk['e']=blk['at']
        if a!=blk['e'] and not (0<a-blk['e']<=16): finish(); blk=None
        else:
            blk['e']=a+4+4*len(V); blk['n']+=1+len(V)
            if r==0x1e9c: blk['k'].add('program'); blk['p']+=struct.pack('>2I',*(tuple(V)+(0,0))[:2]); blk['start']=tuple(V)
            elif 0xb80<=r<0xc00: blk['p']+=struct.pack('>%dI'%len(V),*V); blk['i']+=len(V)//4
            elif r==0x1efc: blk['k'].add('constants')
            elif r==0x100: pass
            else: blk['k'].add('state')
    if blk is None and r==0x1e9c: S[st]['program in the stream']+=1
    if r==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96 and q%2==0: st=q//2
    if r==0x8e4: S[st]['pixel program set']+=1; S[st]['pixel program the same']+= V[0]==fp; fp=V[0]
if blk: finish()
T=collections.Counter()
for s in sorted(S):
    c=S[s]; T.update(c); print('step %2d:'%s,', '.join('%s %d'%(k,v) for k,v in sorted(c.items())),'| different programs %d with %d instructions'%(len(VP[s]),sum(VP[s].values())) if VP[s] else '')
print('sum:',', '.join('%s %d'%(k,v) for k,v in sorted(T.items())))
