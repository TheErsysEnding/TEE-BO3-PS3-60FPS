"""t_down.py: test of down.S + down.c in the interpreter: the game's own function draws the post-processing on the snapshot; the command lists before / after are played through a small model of the chip's registers:
the first draw must be gone, at the second one only the registers of its picture and program may differ, at all later draws and at the end every register must be the same.  Then every possible end of the command block, damaged lists, unknown program"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import json, subprocess, sys, time, random
sys.path[:0]=['@BO3@/build/wf2/post/down','@BO3@/build/wf2/post']
sys.path.insert(0,'@BO3@/src/ppc'); import ppcrun
if os.environ.get('ELF'): ppcrun.BASE=os.environ['ELF']       # another program file: ELF=@BO3@/build/patch/zm_t36s.elf
from t_cube import *
import pm; D='@BO3@/build/wf2/post/down/'; CFG=(os.environ.get('CFG') or 'live')+'.json'; os.environ['BUILD']='bo3zmt36s'
print(subprocess.run([sys.executable,'@BO3@/src/partlive.py',D+CFG],capture_output=True,text=True,env=dict(os.environ,PYTHONIOENCODING='utf8')).stdout.strip().split('\n')[-2][:200])
J=json.load(open(D+CFG)); wk=0x2c9ea40; code=open(D+'down.bin','rb').read(); f1=pm.M('frame1',None); sym={}; T=(0xc31dbc40,0xc31dc280); HD=(0x306411c0,0x306421d0); FP=[open(D+'down_%s.fp'%k,'rb').read() for k in 'ab']
for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe',D+'down.elf'],capture_output=True,text=True).stdout.splitlines():
    x=l.split()
    if len(x)==3: sym[x[2]]=int(x[0],16)
at=sym['down_draw']; m.map(0xc31c0000,0x50000); m.write(0xc31c7000,f1.rd(0xc31c7000,0x38000)); ref=m.read(0xc31c7000,0x38000); m.write(wk,bytes(64)); m.write(at,code)
print('heads of the two programs whose places we take: %s'%[['%08x'%m.r32(h+4*i) for i in range(4)] for h in HD])
def lists():
    p0=m.r32(c+8); r=m.call(0x3d5ae0,vp); assert not r.abi,r.abi; p1=m.r32(c+8); return (m.read(p0,p1-p0) if p1>p0 else b''),r.n
def play(b):
    """list of (registers, words of the draw) at every BEGIN; registers at the end"""
    R={}; D=[]; X=cmds(b); i=0
    while i<len(X):
        h,v=X[i]
        if h&0x3ffff==0x1808 and v and v[0]:
            j=i; Q=[]
            while True:
                Q.append(X[j])
                if X[j][0]&0x3ffff==0x1808 and X[j][1]==(0,): break
                j+=1
            D.append((dict(R),Q)); i=j+1; continue
        if h&3==2 and h: R['call',h&~3]=1                      # sublist of the game: only noted
        elif h&0x40000000:
            for q in v: R[h&0xfffc]=q
        elif h&0xfffc==0x1efc: R[('const',v[0])]=v[1:]
        else:
            for k,q in enumerate(v): R[(h&0xfffc)+4*k]=q
        i+=1
    return D,R
IG={0x1680,0x16a0,0x181c}                                  # places of the vertex data in the ring: another one in every call
def diff(a,b): return {k:(a.get(k),b.get(k)) for k in set(a)|set(b) if a.get(k)!=b.get(k) and k not in IG}
f=lambda d:' '.join('%s:%s>%s'%('%x'%k if isinstance(k,int) else k,'-' if x is None else '%x'%x if isinstance(x,int) else x,'-' if y is None else '%x'%y if isinstance(y,int) else y) for k,(x,y) in sorted(d.items(),key=str))
WANT={0:{0x1a00:0xf80000,0x1a0c:0x80060070,0x1a18:0x3c002d0,0x1840:0x101000,0x8e4:0x31dbc41,0x1d60:0x8000400},2:{0x1a00:0xf80000,0x1a0c:0x80060000,0x1a18:0x3c002d0,0x1840:0x101000,0x8e4:0x31dc281,0x1d60:0x8000400}}
def check(B,mode,DA,RA):
    """'game', 'one' or an error text"""
    DB,RB=play(B); e=diff(RA,RB)
    if e: return 'end of the list: '+f(e)
    if len(DB)==len(DA): 
        for i,((ra,qa),(rb,qb)) in enumerate(zip(DA,DB)):
            if diff(ra,rb) or qa!=qb: return 'draw %d differs: %s'%(i,f(diff(ra,rb)))
        return 'game'
    if len(DB)!=len(DA)-1: return '%d draws'%len(DB)
    for i,((ra,qa),(rb,qb)) in enumerate(zip(DA[1:],DB)):
        d=diff(ra,rb); w=WANT[mode] if i==0 else {}
        if qa!=qb and not (i==13 and [z for h,v in qb if h&0xfffc==0x1824 for z in v]==[0x1000000,0x1000002]): return 'draw %d: other triangle'%(i+1)      # the last draw: 4 corners in one or two steps, depends on the place in the ring (the unchanged game does the same)
        if {k:v[1] for k,v in d.items()}!={k:v for k,v in w.items() if ra.get(k)!=v}: return 'draw %d: %s'%(i+1,f(d))
    return 'one'
lists(); A,na=lists(); DA,RA=play(A); print('the game: %d draws, %d instructions, %d bytes of commands'%(len(DA),na,len(A)))
def W(): return dict(zip(('mode','done','left','why','installed','unknown'),m.r32(wk,6)))
if __name__=='__main__':
    for x,o,n in J['parts']['down']['places']: x=int(x,16); assert m.r32(x)==int(o,16),(hex(x),hex(m.r32(x))); m.w32(x,0x48000001|(sym[n.split()[1]]-x)&0x3fffffc)
    for md in ((1,0,0,2,2,1,0) if CFG=='live.json' else (1,0,0,1,0)):
        m.w32(wk,md); B,nb=lists(); print('word %d: %s, %+d instructions, %+d bytes of commands'%(md,check(B,md,DA,RA),nb-na,len(B)-len(A)),W())
    now=m.read(0xc31c7000,0x38000); ch=[i+0xc31c7000 for i in range(0x38000) if now[i]!=ref[i]]
    print('changed bytes in the chip memory: %x..%x; our programs stand there:'%(ch[0],ch[-1]),[now[t-0xc31c7000:t-0xc31c7000+len(p)]==p for t,p in zip(T,FP)],'all changes inside of the two places:',all(any(t<=a<t+n*16 for t,n in zip(T,(27,28))) for a in ch),'marks %04x %04x'%tuple(m.r32(h+12)&0xffff for h in HD))
    # every possible end of the command block; the callback (the game's own way to a new block) is played by python
    m.w32(wk,0); lists(); B,nb=lists(); nwords=len(B)//4; cbd=m.r32(c+12); code_cb=m.r32(cbd); st={'n':0,'at':[]}; SEG=0x30140000; BASE0=0x30100000; m.keep()
    def newblock(mm):
        cur=m.r32(c+8); st['n']+=1; st['at'].append(cur); nb=SEG+0x8000*st['n']; m.w32(cur,0x20000000|(nb-0x30000000)); m.w32(c,nb,nb+0x7ff0,nb); return 0
    m.hook(code_cb,py=newblock)
    def follow(p,end):
        o=bytearray(); k=0; blk=[(BASE0,4*(nwords+200))]+[(SEG+0x8000*(i+1),0x7ff0) for i in range(st['n'])]; mem=[(a,m.read(a,n)) for a,n in blk]
        def w32(q):
            for a,d in mem:
                if a<=q<a+len(d): return struct.unpack_from('>I',d,q-a)[0],d,q-a
            raise ValueError(hex(q))
        while p!=end:
            w,d,i=w32(p)
            if w==0x20000000|(p-0x30000000): o+=struct.pack('>I',w); p+=4; continue
            if w&0xe0000003==0x20000000: p=0x30000000+(w&0x1ffffffc); k+=1; assert k<50; continue
            n=w>>18&2047 if not w&3 else 0; o+=d[i:i+4+4*n]; p+=4+4*n
        return bytes(o),k
    res={}; bad=0; T0=time.time(); why={}
    for cut in range(40,nwords+60):
        m.reset(); st['n']=0; st['at']=[]; m.w32(c,BASE0,BASE0+4*cut,BASE0); r=m.call(0x3d5ae0,vp); assert not r.abi; L,k=follow(BASE0,m.r32(c+8)); q=check(L,0,DA,RA); w=W(); res[q,k]=res.get((q,k),0)+1
        if q=='game': why[w['why']]=why.get(w['why'],0)+1
        if q not in ('game','one'):
            bad+=1; print('cut',cut,q)
            if bad>3: break
        if time.time()-T0>420: print('stopped at',cut); break
    print('every end of the command block (%d places of %d): wrong %d; result, new blocks: times'%(sum(res.values()),nwords+20,bad),res,'reasons for leaving it:',why); m.close()
