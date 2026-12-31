"""t_short.py [fire r20] [gun]: the complete way of a draw of step 36: loader + end of the front end (processor code), drawing job r_draw_lit, then the job r_shaderpatch_ps3 with the shortener of bo3zmt35s on the records of that drawing job.  What the chip gets for every draw: finished program and the commands in front of the draw"""
import sys; B=sys.argv[1:]; sys.argv=['x']; from t_job import *
PAT=open(H+'pat35.bin','rb').read(); FPO=open(H+'fpo35.bin','rb').read(); RCP=0x1cc5ae8
def patch(m,x,put,ent,log=False,fin=None):
    """runs the shortener job for one queue entry on the memory the drawing job x has left"""
    s=msim.Script(); img=bytearray(PAT); 
    if fin: img[fin:fin+4]=P32(0x307fff80)
    Q=[0]*32; Q[7]=RCP; Q[9:12]=[0x2552200,0xe13740,0xe137c0]; Q[12:16]=ent; Q[30]=0xbe8680; Q[31]=len(PAT)
    s.L(0x4000,bytes(img)); s.M(0xbe8680,PAT); s.M(0xdc8400,FPO); s.L(0x3f80,P32(*Q)); s.L(0x3e00,P32(0,0,0,0)); s.R(0,0x3fffc); s.R(1,0x3ffd0,0x3ffd0-0x30000); s.R(3,*[0x3f80]*4)
    for a,b in put: s.M(a,b)
    s.M(x.base,x.mem.tobytes()); s.X(0x4000,None,400); s.D(x.base,4*len(x.mem),'pool'); s.d(0,0x40000,'ls'); s.D(0xcd000000,0x2000000,'vram')
    O_,txt,rc=msim.run('p35',m.regions()+[('-',0x03f00000,0x1000,0),('-',0xc0000000,0x10000000,0)],s,'r_p35',dict(SECS=100,**(dict(LOG=1) if log else {})))
    return O_,txt,rc
def chain(m,fd,put,kind=19,old=None):
    """drawing job + shortener job; for every draw: (finished program as the chip reads it, control word, template, constants of the record in force)"""
    x=run(m,'l35',IMG,kind,fd,put=put,log=True,dump=0x90000,extra=[(0x1c25000,0x1000)]); qe=[int(l.split(' ea ')[1][:8],16) for l in x.txt.split('\n') if ' dma 20 ' in l and '(23ab8)' in l]; assert len(qe)==1 and 0x1c25000<=qe[0]<0x1c26000,qe; e=[int(v) for v in np.frombuffer(x.extra[0x1c25000],'>u4')[(qe[0]-0x1c25000)//4:][:4]]; O0=follow(x); F=force((x,O0,(None,None)))
    O_,txt,rc=patch(m,x,put,e,True); assert not rc and len(O_)==4,(rc,txt[-400:]); cyc=O_[0][2][2]; mem=np.frombuffer(O_[1][2],'>u4'); vr=O_[3][2]
    class Y: pass
    mem=mem.copy(); i=np.arange(len(mem),dtype=np.int64)*4+x.base; mem[mem==((i+4-0x30000000)|0x20000000)]=0          # places the shortener has released (jump to the next word)
    y=Y(); y.__dict__.update(x.__dict__); y.mem=mem; O=follow(y); R=[]; prog=ctl=None
    for a,w,V in O:
        if type(w) is str: continue
        me=w&0xfffc
        for k,v in enumerate(V):
            r=me if w>>30&1 else me+4*k
            if r==0x8e4: prog=v
            if r==0x1d60: ctl=v
            if r==0x1808 and v==0: R.append((prog,ctl))
    if len(R)!=len(F):
        print(len(R),len(F),len(O),len(O0)); a=O[-1][0]; i=(a-y.base)//4; print('%x'%a,['%x'%v for v in mem[i:i+60]]); print(['%x'%v for v in x.mem[i:i+60]]); print('base %x fresh %x'%(y.base,y.base+y.fresh)); raise SystemExit
    G=[]; W=collections.OrderedDict(); wr={}
    for l in txt.split('\n'):
        q=re.match(r'\s+dma 20 ls 1ed80 ea (\w+) n (\w+) ',l)
        if q: wr[int(q[1],16)]=int(q[2],16)
    sw=lambda b: np.frombuffer(b,'>u2').reshape(-1,2)[:,::-1].astype('>u2').tobytes()
    for (p,c),(t,C) in zip(R,F):
        ea=(p&~3)+0xc0000000; assert p&3==1 and ea in wr,(hex(p),hex(ea)); b=vr[ea-0xcd000000:][:wr[ea]]; n=0          # up to the end bit of the program (the rest of the piece is old)
        while 1:
            w=struct.unpack('>4I',b[n:n+16]); h=[(v>>16|v<<16)&0xffffffff for v in w]; n+=16
            if any((v&0x3)==2 for v in h[1:4]): n+=16
            if h[0]&1: break
        G.append((b[:n],c,t,C))
    return G,cyc,x
def pixels(a,b,NB=400,tag='x'):
    """old against new finished program of every draw with random inputs (c/eqz.c: 8 bit picture memory, all blendings of the draw)"""
    sys.path[:0]=['@BO3@/build/wf2/post/dz']; import lib; it={int.from_bytes(N.code[N.ITEMS-N.AT+16*k+4:N.ITEMS-N.AT+16*k+8],'big'):N.ROLE[k] for k in range(8)}; J=collections.OrderedDict()
    for (p,c,t,C),(q,d,u,D) in zip(a,b):
        if u not in it: assert (p,c,t)==(q,d,u); continue
        n=it[u]; V=lambda k: [F32(v) for v in D[lib.ROLE[n].index(k)]]; mk=[F32(v) for v in D[0][1:4]]; fl=lib.BL[n]|(4 if mk[0] else 0)|(8 if mk[1] else 0)|(2048 if mk[2]==2 else 0); assert fl&3==2 or mk[2]>0
        nx,ny=V('n')[:2] if 'n' in lib.ROLE[n] else (4*63/64,.1/64); e=V('e')[0] if 'e' in lib.ROLE[n] else 1; J.setdefault((p,q,c&0xc0,d&0xc0,fl,nx,ny,1/max(e,1e-3),n),[0])[0]+=1
    with open('@BO3@/build/wf2/post/nd/x/chain.bin','wb') as f:
        for i,((p,q,c,d,fl,nx,ny,e,n),z) in enumerate(J.items()): f.write(struct.pack('<8I4f',i,fl,c,d,len(p),len(q),NB,i+1,nx,ny,e,0)+p+q)
    r=lib.wsl('V=3 J=2 sh @BO3_WSL@/build/wf2/post/nd/runz.sh x/chain.bin %d'%len(J)); T=[0]*8; mx=0; nan=0
    for z in r.split('\n'):
        w=z.split()
        if len(w)<13 or z.startswith('#'): continue
        T[0]+=int(w[2]); mx=max(mx,int(w[3])); nan+=int(w[11])-int(w[10])
        for j in range(5): T[1+j]+=int(w[4+j])
    print('   pixel test of the finished programs: %d different pairs of %d draws, %d pixels, largest difference %d, by 1..4, more: %s (%.2f %%, %.4f %% by 2 and more), more not-a-number than before %d'%(len(J),sum(z[0] for z in J.values()),T[0],mx,T[1:6],100*T[1]/max(1,T[0]),100*sum(T[2:6])/max(1,T[0]),nan))
if __name__=='__main__':
  for sn in (B or ['fire','r20']):
    m=Mem(sn); fd=m.u(0x195b7f0+6248); view=m.u(fd+0xda2cc); base=[(N.AT,N.code)]; P=prepare(sn,view,[]); 
    a,ca,_=chain(m,fd,base); b,cb,_=chain(m,fd,base+P); print(sn,'draws',len(a),len(b),'shortener job %.3f %.3f ms'%(ca/3.192e6,cb/3.192e6)); K=collections.Counter()
    for (p,c,t,C),(q,d,u,D) in zip(a,b): K[('%x'%t,'%x'%u,len(p)//16,len(q)//16,'%x'%c,'%x'%d,tuple('%g'%F32(v) for v in D[0][1:4]))]+=1
    for k,n in sorted(K.items()): print('  ',n,k)
    pixels(a,b)
