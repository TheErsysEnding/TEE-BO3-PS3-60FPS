"""t_early.py snap cases [seed]: the moved loops and job starts of part early (first / second / lists / rest) against the original three calls 3e93ec, 3e8050, 3e8480, with random visibility bytes, flags, entities, split point.
Compared: all changed memory, the jobs (definition, argument block, group) one entity at a time"""
import sys, os, struct, random, collections, json; AA=sys.argv[1:]; sys.argv=['x']; import tst; from tst import *
TR={}
snap,cases,seed=AA[0],int(AA[1]),int(AA[2]) if len(AA)>2 else 1; R=random.Random(seed)
B_,V_=build('@BO3@/build/wf1/r2_waitdraw/early/live.json') if 0 else (None,None)
import shutil; J=json.load(open('@BO3@/build/wf1/r2_waitdraw/early/live.json')); AT=next((a[3:] for a in AA if a.startswith('at=')),None); J.update(at=AT) if AT else None; CF='@BO3@/build/wf1/attack_r2_main/bld/early%d.json'%os.getpid(); json.dump(J,open(CF,'w')); B_,V_=build(CF)
sym=base.SYM['early']; m=mach(snap,'main',B_,()); WORK=0x2c9eac0; P=[(a,w) for a,w in V_['1']]; OLD=[(a,m.r32(a)) for a,w in P]
st={}
def stop(m): st['r']=m.regs.copy(); st['view']=m.regs.r[3]&0xffffffff; return 'original'
m.hook(0x41e9b4,stop=True); r=go(m,'main',snap); assert m.regs.pc==0x41e9b4,m.where(r); view=m.regs.r[3]&0xffffffff; m.unhook(0x41e9b4); st['r']=m.regs.copy(); m.reset(); m.keep(); print('view %x'%view,'figures',m.r32(0x1bcfa14),'models',m.r32(0x1bf461c))
jobs=[]
def rec(m):
    g=m.regs.r; d=g[3]&0xffffffff; jobs.append((d,m.read(g[4]&0xffffffff,m.r32(d+4)),g[5]&0xffffffff,g[6]&0xffffffff)); return 0
for a in (0xd20120,0x61e514): m.hook(a,py=rec,args=0,log=False)
m.option('cleanstack',1); m.hook(0xdc3c3c,ret=0,log=False); m.hook(0x61e640,ret=0,log=False)
def flat(L):
    """jobs cut into single entities"""
    o=[]
    for d,b,g,c in L:
        w=struct.unpack('>14I',b); first,n=w[11],w[12]
        if d in (0xe0b900,0xe0b930): o+=[(d,w[:11],i,w[13],g,c) for i in range(first,first+n)]
        else: o.append((d,w,g,c))
    return o
F0,M0=m.r32(0x1bcfa14),m.r32(0x1bf461c); vis=m.r32(0x1c23284,7); none=m.r32(0x1975014); cl=struct.unpack('b',m.read(0x1c23280,1))[0]; hid=m.r32(0x1971d20+4*cl); mask=0x19719bc+864*cl; st0=st['r']
bad=0; C=collections.Counter()
for t in range(cases):
    m.reset(); pr=R.choice((.05,.3,.7,.97)); W=[]
    rb=lambda n,p: bytes(R.choice((1,1,2,3,0x80)) if R.random()<p else 0 for _ in range(n))
    for v in set(vis): W.append((v,rb(1024,pr*R.random())))
    W.append((hid,rb(1024,.8)))
    for k in range(7): W.append((0x1c0b620+0x400*k,rb(1024,pr)));
    if R.random()<.5:
        for k in range(3): W.append((mask+288*k,struct.pack('>I',R.choice((0,1,2,0x100,0xffffffff)))))
    nf,nm=R.choice((F0,F0,0,1,min(F0,40))),R.choice((M0,M0,M0,0,1,17,33)); W+= [(0x1bcfa14,struct.pack('>I',nf)),(0x1bf461c,struct.pack('>I',nm))]
    for i in range(nm):
        if R.random()<.15: a=0x1bf4620+92*i+0x50; w=m.r32(a); W.append((a,struct.pack('>I',w&0xffff0000|none)))
    for a,b in W: m.write(a,b)
    split=R.choice((nm,nm,0,1,R.randint(0,nm))) if nm else 0; fs=nf                       # models when fx_post_update was issued
    if R.random()<.1: m.w32(0x1c23228,R.choice((0,3)))
    m.keep()
    def run(new):
        jobs.clear(); m.reset(); rr=dict(r20=view,r1=st0.r[1]&0xffffffff)
        for a,w in (P if new else OLD): m.poke(a,struct.pack('>I',w))
        if new:
            m.poke(WORK,struct.pack('>7I',1,split+1,0,0,0,0,0)); m.poke(0x1bf461c,struct.pack('>I',R.choice((split,nm))))      # effects may have added some already
            r=m.call(sym['h_first'],0xe0cf40,regs=rr,check=False); assert r.stop=='ret',m.where(r)
            m.poke(0x1bf461c,struct.pack('>I',nm)); assert m.r32(WORK+8)==1
            seq=((sym['h_second'],(view,)),(sym['h_lists'],(0x1c24cd0,0x30,0x1c24d00,0x30)),(sym['h_rest'],(view,0x1c24cd0,0x1c24d00)))
        else: seq=((0x3e93ec,(view,)),(0x3e8050,(0x1c24cd0,0x30,0x1c24d00,0x30)),(0x3e8480,(view,0x1c24cd0,0x1c24d00)))
        n=0
        for f,a in seq: r=m.call(f,*a,regs=rr,check=False,limit=10**7); assert r.stop=='ret',m.where(r); n+=r.n; assert not r.abi,(hex(f),r.abi)
        return {a+i:c for a,o,b in m.changed() for i,c in enumerate(b)},flat(jobs),len(jobs)
    a,ja,na=run(0); A={x:a.get(x) for x in a}; b,jb,nb=run(1)
    code={x+i for x,_ in P for i in range(4)}; ig=lambda x: x in code or WORK<=x<WORK+64 or 0x1bf461c<=x<0x1bf4620
    d=[x for x in set(a)|set(b) if a.get(x)!=b.get(x) and not ig(x)]
    if d:                                                  # a byte that only one run touched may have its old value in the other
        m.reset(); d=[x for x in d if (a[x] if x in a else m.read(x,1)[0])!=(b[x] if x in b else m.read(x,1)[0])]
    C['jobs %s'%('same' if collections.Counter(ja)==collections.Counter(jb) else 'DIFFERENT')]+=1; C['split' if 0<split<nm else 'all' if split==nm else 'none']+=1
    order=[x for x in ja]==[x for x in jb] if split==nm else True
    if d or collections.Counter(ja)!=collections.Counter(jb):
        bad+=1
        if bad<4:
            wa=sorted({x&~3 for x in d})[:10]; ra={}; rbb={}
            print('   ',[('%x'%x,''.join('%02x'%(a[x+i] if x+i in a else 256-1) for i in range(4)),''.join('%02x'%(b[x+i] if x+i in b else 255) for i in range(4))) for x in wa])
            a2,_,_=run(0); print('    original twice:',len([x for x in set(a)|set(a2) if a.get(x)!=a2.get(x)]))
        if bad<5: print('case',t,'nf',nf,'nm',nm,'split',split,'memory',len(d),['%x'%x for x in sorted(d)[:12]],'jobs',len(ja),len(jb),[x for x in ja if x not in jb][:2],[x for x in jb if x not in ja][:2])
print(snap,'cases',cases,'different',bad,dict(C)); m.close()
