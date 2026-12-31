"""tdraw.py rec [direct]: runs the machine code of cull.c (translated, sim/) for every figure draw of a recorded picture like the game would do it:
one bone job per draw notes its figure, then the camera is 'finished' and an extra job works through the list ('direct': the camera is finished before the bone jobs).
The new index lists are compared with ocnt.py (the same rules in double precision)."""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); ARG=sys.argv[1:]
from surf import *; import ocnt as cnt, simlib, struct, pickle
from tric import fifo
FD=0x01000000; POOL=0x3a000000; MB=0x02000000; HEAD=0x36fb00; TABLE=HEAD+0x2000; PIC=28366; MARK=0x0c0a11ed; f4=lambda a: np.asarray(a,'>f4').tobytes()
def world(c,eye):
    """c372..c375 of the chip -> the four rows as the camera record of the game holds them: the last row is the one of the world (c375 = eye * matrix + last row is made of it by the drawing job, and by camera() in cull.c)"""
    r=np.array(c,np.float64).reshape(4,4); e=np.asarray(eye,np.float64)[:3]; r[3]=np.float32(r[3]-e@r[:3]); return r.astype(np.float32)
def frame(s,rows,eye):
    """the block of the picture: camera, number of the picture, command memory"""
    s.M(POOL+HEAD+0x80,f4(rows)+f4(list(eye)+[1])); s.M(FD+0xda260,simlib.P32(0,0,0,1)); s.M(FD+0xca500,simlib.P32(0,0,POOL,0)); s.M(FD+0xca600,simlib.P32(0,0,0,PIC)); s.M(POOL+HEAD,simlib.P32(PIC-2,PIC-2,0,5,5,0,0,0,*[0xffffffff]*8))
def pieces(mats):
    """the lead's bone commands of one model: pieces of 144 bytes"""
    b=b''; k=0
    for i in range(0,len(mats),128): b+=simlib.P32(0x20000 if not k else 0,0,0x841efc,8*k)+(mats[i:i+128]+bytes(128))[:128]; k+=1
    return b
def job(s,ents,n,size,origin,mats,off):
    """command and local store of one bone job at the moment when its matrices are ready"""
    c=bytearray(0xe0); c[0:4]=simlib.P32(ents); c[32:44]=f4(origin); struct.pack_into('>HHH',c,44,n,0,size); struct.pack_into('>H',c,48,size)
    if mats is None: c[52:56]=simlib.P32(MARK)
    s.L(0x3e000,c); s.L(0x3e200,bytes(512)); s.L(0x3e200+360,simlib.P32(FD)); s.L(0x19c00,simlib.P32(0x3e000,0,0,0)); s.L(0x19c50,simlib.P32(0x3e200,0,0,0)); ls=0x17700
    if mats is not None: s.L(ls,mats)
    s.R(0,0x3fffc); s.R(1,0x3f000,0x8000); s.R(3,ls); s.R(4,off); s.R(5,len(mats) if mats is not None else 0); s.X(0x1d020)
def chip(rd,w):
    """follows a word of the table like the chip does: list of (first, count) and the state, or None"""
    if w==0x20000: return None
    assert w>>29==1,hex(w); a=(w&0x1fffffff)+0x30000000; O=[]; st={}; 
    while 1:
        x=rd(a); a+=4
        if x==0x20000: return st,O
        n=x>>18&0x7ff; me=x&0xffff if x>>30==1 else x&0x1ffc; ni=x>>30&1
        for k in range(n):
            v=rd(a); a+=4; q=(x&0x1ffc) if ni else (x&0x1ffc)+4*k
            if q==0x1824: O.append((v&0xffffff,(v>>24)+1))
            else: st.setdefault(q,[]).append(v)
if __name__=='__main__':
    rec=ARG[0]; m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); R=match(m,L); S=[d for d in L if d.step==15 and d.k=='SKIN']+[d for d in L if d.step==14 and d.k=='SKIN' and d.G.get(0x183c,0)==1]; cnt.SGN=-1; NB={(d.step,d.no):int(sm.attr(d,15,np.unique(sm.indices(d))).max())+1 for d in S}; texbones(m,[d for d in S if NB[d.step,d.no]>122]); direct='direct' in ARG
    s=simlib.Script(); cull=open('@BO3@/build/wf2/attack_order_b/cull/cull.bin','rb').read(); s.L(0x1d000,cull); J=[]; ey=f32(S[0].C[411])[:3]; frame(s,world(f32(S[0].C[372:376]),ey),ey); print('eye',ey,'origin - eye',f32(S[0].C[379])[:3])
    if direct: s.M(POOL+HEAD+4,simlib.P32(PIC))
    off=0
    for i,d in enumerate(S):
        q=f32(d.C[372:376])[:,[0,1,3]]; q0=f32(S[0].C[372:376])[:,[0,1,3]]; assert (d.step==14 or (d.C[372:376]==S[0].C[372:376]).all()) and abs(q[:3]-q0[:3]).max()<1e-6 and (d.C[379]==S[0].C[379]).all()
        nb=NB[d.step,d.no]; sf=int(R[drawkey(d)][0]); mats=TB[(d.step,d.no)][:nb].tobytes() if nb>122 else d.C[:3*nb].astype('>u4').tobytes(); nt=sum(c for f,c in d.R)//3; ent=0x3000+36*i; og=ey+f32(d.C[379])[:3]; assert (og-ey==f32(d.C[379])[:3]).all()
        s.M(FD+ent,simlib.P32(off,sf,0)+bytes((0,nb,0,0))+bytes(20)); s.M(POOL+HEAD+0xa000+(off>>7)*144,pieces(mats)); job(s,FD+ent,1,36,og,mats,off); J.append((d,nb,nt,POOL+TABLE+(ent>>5<<2))); off+=(len(mats)+127)&~127
    if not direct: s.D(POOL+HEAD,0x100); s.M(POOL+HEAD+4,simlib.P32(PIC))
    for k in range(3): job(s,0,0,0,[0,0,0],None,0)
    assert off<2000*128,off; s.D(POOL,0x400000); s.D(FD+0xda260,16)
    regs=[(m.p if hasattr(m,'p') else '@BO3@/logs/snap/%s/frame.cmd'%rec,r[0],r[1],r[3]) for r in m.R]+[('-',FD,0x100000,0),('-',MB,0x400000,0),('-',POOL,0x400000,0)]
    O,txt,rc=simlib.run('cull',regs,s,'t_'+rec,dict(PROF='prof_%s.txt'%rec)); print(txt[-1500:],'rc',rc); tot=collections.Counter(); K={}; X=[o[2] for o in O if o[0]=='X']; D=[o[2] for o in O if o[0]=='D']
    if not direct: h=struct.unpack('>16I',D[0][:64]); print('list',h[:5],[hex(v) for v in h[8:]]); assert h[0]==PIC and h[3]==len(J) and sum(bin(v).count('1') for v in h[8:])==len(J)
    mem=D[-2]; rd=lambda a: struct.unpack_from('>I',mem,a-POOL)[0]; assert all(x[0]==1 for x in X)
    nj=len(J); print('bone jobs: %.0f cycles each, %d transfers; extra jobs: %s cycles, %d transfers, %d KB; command memory used %x'%(np.mean([x[2] for x in X[:nj]]),X[1][6],[x[2] for x in X[nj:]],X[nj][6],X[nj][7]>>10,struct.unpack('>4I',D[-1])[2])); tot['cycles']=sum(x[2] for x in X)
    for i,(d,nb,nt,slot) in enumerate(J):
        w=rd(slot); tot['tri in']+=nt; tot['draws']+=1; r=chip(rd,w); z=cnt.keep(d,near=4.0,marg=.25,add=.125)
        I=sm.indices(d).reshape(-1,3)
        if r is None: got=np.zeros((0,3),np.int64)
        else:
            st,rg=r; n=sum(c for f,c in rg); assert st[0x1714]==[0] and st[0x1808]==[5,0]
            if st[0x1820][0]==0x11 and st[0x181c][0]>=POOL-0x30000000:
                a=st[0x181c][0]+0x30000000-POOL; assert a%128==0; got=np.frombuffer(mem,'>u2',n,a).astype(np.int64).reshape(-1,3); tot['new lists']+=1
            else:
                assert (st[0x181c][0],st[0x1820][0])==(d.G[0x181c],d.G[0x1820]) and rg==d.R,(hex(st[0x181c][0]),hex(d.G[0x181c]),rg[:3],d.R[:3]); got=I; tot['full lists']+=1; tot['full tri']+=nt
        tot['tri out']+=len(got)
        if z is None: tot['no reference']+=1; print('no reference',d.step,d.no,nt,len(got)); K[d.step,d.no]=got; continue
        k=z[1]; want=I[k]; K[d.step,d.no]=got
        if len(got)==len(I): continue
        tot['step %d corners before'%d.step]+=int(fifo(I.reshape(-1))); tot['step %d corners after'%d.step]+=int(fifo(got.reshape(-1))) if len(got) else 0
        # position of each triangle of the new list in the old one (order must be kept)
        p=0; ok=np.zeros(len(I),bool); lst=[tuple(t) for t in I.tolist()]
        for t in map(tuple,got.tolist()):
            while lst[p]!=t: p+=1
            ok[p]=True; p+=1
        tot['more than reference']+=int((ok&~k).sum()); tot['fewer than reference']+=int((k&~ok).sum()); tot['empty']+=r is None
        tot['V out']+=int(fifo(got.reshape(-1))) if len(got) else 0
    for k,v in tot.items(): print('%-22s %d'%(k,v))
    print('time at 3.192 GHz %.3f ms, cycles per corner+triangle %.1f'%(tot['cycles']/3.192e6,tot['cycles']/(tot['tri in']*2)))
    pickle.dump(K,open('new_%s.pkl'%rec,'wb'),4)
