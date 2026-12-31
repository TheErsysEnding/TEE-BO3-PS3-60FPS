"""t4.py snap [cur] n=trials seed=s [skin=4 lit=4 cull=4] [mode=2] [sw=2] [nodraw]: complete course of one picture with real job programs on 5 processors at the same time: every figure has its own bone job, the main processor finishes the camera
at any moment and starts the extra jobs, the drawing jobs of the steps 2 and 13 run in between (any processor, any moment, programs are only loaded when the last job was another one). Before the picture the line HEAD and the
table hold the words of an older picture (all 'nothing left' or old places). Reference: the original programs in quiet order. The chip model compares every draw, python checks lists and left out surfaces against the quiet run"""
import sys; from h4 import *; import skel
A=sys.argv[1:]; opt=dict(a.split('=',1) for a in A if '=' in a); name=A[0]; sc=Scene(name,'cur' in A); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; N=int(opt.get('n','10')); seed=int(opt.get('seed','1')); TAG=opt.get('tag',''); rng=random.Random(seed); V=opt.get('v','5'); SK,LT,CU='skin'+opt.get('skin',V),'lit'+opt.get('lit',V),opt.get('cull',V); STS=[2,13]; NONE=0x20000000|(pool+(TABLE+0x7ffc if CU[0]=='5' else NONEP)-0x30000000); base=pool+sc.used; DN=0xa8000 if 'more' in opt else 0x80000
rows=skel.rows_of(sc); BC=[]; SH=int(opt.get('shift','0'),16); SHM=[]
if SH:                                              # all surfaces of figures lie SH bytes further behind (second half of the table): entries copied, the lists of the drawing jobs changed
    want={e[0]>>2 for e in sc.E}; n=m.u(fd+0xca614)//4; SHM.append((fd+SH,m.arr(fd,n).tobytes()))
    for st in STS:
        a=sc.cmd(st)[3]; L_=np.frombuffer(m.arr(m.u(a),2*m.u(a+4)).tobytes(),'>u2').reshape(-1,4).copy(); hit=np.isin(L_[:,3],list(want))&((L_[:,0]&0xf0)==0x70); L_[hit,3]+=SH>>2; SHM.append((m.u(a),L_.tobytes())); print('step',st,'surfaces',len(L_),'moved',int(hit.sum()))
    sc.E=[(e[0]+SH,*e[1:]) for e in sc.E]; sc.F=[[(e[0]+SH,*e[1:]) for e in f] for f in sc.F]
for k,f in enumerate(sc.F): nb,mask=skel.bones(f); BC.append(command(fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
MORE=[]; at_=(m.u(fd+0xca614)+15)//16*16
for k in range(int(opt.get('more','0'))):          # more figures than the picture has: copies with entries of their own behind the last ones (no list draws them)
    f=sc.F[k%len(sc.F)]; nb,mask=skel.bones(f); n=36*len(f); assert at_+n<=0x40000; MORE.append((fd+at_,m.arr(fd+f[0][0],n//4).tobytes())); BC.append(command(fd+at_,len(f),n,nb,skel.DATA+skel.STEP*(k%len(sc.F)),sc.org,mask)); at_=(at_+n+15)//16*16
cu=AD['cull'+CU[0]]; CULL=open(opt.get('cullbin',AB+'bin/cull%s.bin'%CU),'rb').read(); EXTRA=command(cu,0,16,1,cu,(0,0,0),mark=MARK); slots=sorted({e[0]>>5 for e in sc.E})
def data(q): [q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; [q.M(a,b) for a,b in MORE+SHM]; q.fill(pool+ROOM,144*3800,0x11111111)
BOTH=set()
if 'both' in opt:                                   # materials (addresses of their state words) that show their back sides, too: their surfaces must always be drawn with the whole list
    q=Script(); q.seed(1,0); q.img('lit0',points=PT); q.A(0); [sc.lit(q,'lit0',st) for st in STS]; q.run(0); _,txt,_=go(q,sc.regs,'t4s'+TAG,dict(STATE=1)); c=int(opt.get('bits','1')); W=[l.split() for l in txt.split('\n') if l.startswith('STATE')]
    al=sorted({w[11] for w in W}); adr=al if opt['both']=='all' else random.Random(seed).sample(al,int(opt['both'])); BOTH={(int(w[13],16)>>3)+(SH>>5) for w in W if w[11] in adr}
    for a in adr: a=int(a,16); SHM.append((a,P32(m.u(a)&~0xc000|c<<14)))
    print('surfaces with a material that shows its back sides',len(BOTH))
q=Script(); q.seed(seed,0)
for k in {'skin0',SK}: q.img(k,open(opt['skinbin'],'rb').read() if 'skinbin' in opt and k==SK else None)
for k in ('lit0',LT): q.img(k,open(opt['litbin'],'rb').read() if 'litbin' in opt and k==LT else None,points=PT)
for i,st in enumerate(STS):
    q.fresh(); data(q); q.A(1); [sc.bone(q,'skin0',c) for c in BC]; q.run(0); q.D(pool+ROOM,144*3800) if i==0 else None; q.A(0); sc.lit(q,'lit0',st); q.run(0); q.keep(i); q.chip(i,sc.stream(st))
def start(q,quiet=False):
    q.fresh(); data(q); sc.limits(q); q.M(cu,CULL); r=rng.random(); old=NONE if quiet or r<.6 else 0x28123450
    q.M(pool+HEAD,P32(pic-2,pic-2,0,len(sc.F),len(sc.F),0x1000,0x800,0x18000,*[0xffffffff]*8)); q.M(pool+NONEP,P32(0x20000)); q.fill(pool+TABLE,0x8000,old); q.fill(pool+HEAD+0x80,0x50,0x3f800000); q.fill(pool+HEAD+0x100,0x1f00,0x3a3a3a3a)
def camera(q): q.M(pool+HEAD+0x80,sc.cam); q.M(pool+HEAD+4,P32(pic))
def end(q): q.D(pool+HEAD,0x100); q.D(pool+TABLE,0x8000); q.D(fd+0xda260,16); q.D(base,DN); q.D(pool+ROOM,144*3800)
# quiet run of the new programs: all bone jobs, camera, one extra job
start(q,True); q.A(1); [sc.bone(q,SK,c) for c in BC]; q.run(0); camera(q); q.A(1); sc.bone(q,SK,EXTRA); q.run(0); end(q); W_=[]; SHOW=[]
for k in range(N):
    mark_=len(q.b),len(q.want); sw=rng.choice([0,1,1,2,2,2,3,4]) if 'sw' not in opt else int(opt['sw']); start(q); q.seed(rng.randrange(1<<30),int(opt['mode']) if 'mode' in opt else rng.choice([1,2,3,4,4,4])); n=rng.randrange(1,6); L=[[] for _ in range(6)]; J=[('b',c) for c in BC]; rng.shuffle(J) if rng.random()<.5 else None
    if 'dup' in opt: J=J*int(opt['dup'])
    for j in J: L[rng.randrange(n)].append(j)
    for _ in range(sw): l=L[rng.randrange(n)]; l.insert(rng.randrange(0,min(4,len(l)+1)) if 'xearly' in opt else rng.randrange(len(l)//2,len(l)+1),('x',0))
    where=[rng.randrange(6),rng.randrange(6)]; when=rng.choice(['any','any','late','late','early'])
    for i in rng.sample([0,1],2): l=L[where[i]]; p={'any':rng.randrange(len(l)+1),'late':len(l),'early':0}[when]; l.insert(p,('d',STS[i]))
    if where[0]!=where[1] and rng.random()<.3: pass
    SHOW.append(L)
    for p,l in enumerate(L):
        q.A(p); q.L(0,bytes(0x4000))
        for a,b in l:
            if a=='b': sc.bone(q,SK,b)
            elif a=='x': q.op('w',1); sc.bone(q,SK,EXTRA)
            else: q.op('w',1) if when!='early' or rng.random()<.5 else None; q.op('Z',rng.choice([0,0,10,300,3000])); sc.lit(q,LT,b)
    q.A(15); q.op('Z',int(opt['cam']) if 'cam' in opt else rng.choice([0,5,100,2000,8000,20000]))
    for a in range(0,80,16): q.M(pool+HEAD+0x80+a,sc.cam[a:a+16]); q.op('Z',rng.choice([0,0,3]))
    q.M(pool+HEAD+4,P32(pic)); q.op('F'); q.run(1); end(q); W_.append((sw,when,n)); q.keep(4)
    for i,st in enumerate(STS): q.op('l',4+i) if 0 else None
    for i,st in enumerate(STS): q.op('f',4,st); q.chip(4,sc.stream(st)); q.compare(i,4); q.op('e',4); q.op('c')
    q.info()
    if 'only' in opt and int(opt['only'])!=k: del q.b[mark_[0]:],q.want[mark_[1]:]; W_.pop()
if 'only' in opt: N=1; print('processors',[''.join(a if a!='d' else '<%d>'%b for a,b in l) for l in SHOW[int(opt['only'])]],W_)
ID_={s:i for i,s in enumerate(slots)}; O,txt,rc=go(q,sc.regs,'t4'+name+str(seed)+TAG,dict(SECS=900,TABLE='%x'%(pool+TABLE),STAMP='%x'%(pool+ROOM),**({'LATE':{'notes':'%x,%x'%(pool+HEAD+0x100,pool+TABLE),'table':'%x,%x'%(pool+TABLE,pool+TABLE+0x8000),'bones':'%x,%x'%(pool+ROOM,pool+ROOM+144*3800),'lists':'%x,%x'%(base,base+DN)}[opt['late']]} if 'late' in opt else {})),ok=(0,4)); L=[l for l in txt.split('\n') if l.strip()]; bad=[l for l in L if 'WRONG' in l or 'DIFF' in l or 'still' in l]; print('\n'.join(x[:300] for x in bad[:10])); REF=np.frombuffer(O[0],'>u4').reshape(-1,36); R=[O[1],O[2]]; O=O[3:]
FIRST=sorted({e[1]>>7 for e in sc.E}); assert all(REF[f][0]==0x20000 and REF[f][3]==0 for f in FIRST); SP=collections.Counter()
LAST=sorted({max(e[1]+48*e[3]+127 for e in f)>>7 for f in sc.F}-set(FIRST)); print('figures',len(sc.F),'surfaces',len(FIRST),'places behind a figure that belong to nobody',len(LAST))
def stamps(rm,where):
    X=np.frombuffer(rm,'>u4').reshape(-1,36).copy(); good=X[FIRST,1]==pic; SP['surfaces']+=len(FIRST); SP['stamp of the picture']+=int(good.sum()); SP['no or wrong stamp']+=int((~good).sum()); X[FIRST,1]=0; D_=X!=REF; D_[LAST,1:4]=False; SP['jumps back behind the last piece right']+=int((X[LAST,0]==0x20000).sum()); d=np.argwhere(D_); SP['other words different']+=len(d)
    if len(d) or not good.all(): print(where,'STAMP: missing',int((~good).sum()),'other words different',len(d),[(int(a),int(b),hex(X[a,b]),hex(REF[a,b])) for a,b in d[:4]]) if SP['shown']<6 else None; SP['shown']+=1
def lists(tb,mem):
    """slot -> None (nothing left), 'late' (word not there) or (list address, type, pieces, own triangles, bytes of the list)"""
    t=np.frombuffer(tb,'>u4').astype(np.int64); M4=np.frombuffer(mem,'>u4'); K={}
    for s in slots:
        w=int(t[s])
        if w==0x20000: K[s]='late'; continue
        if w&15==12: assert w==NONE,hex(w); K[s]=None; continue
        a=((w&0x1ffffffc)+0x30000000-(16 if CU[0]=='4' else 8 if CU[0]=='5' else 0)-base)//4; assert 0<=a<len(M4)-16,('word outside',hex(w),s)
        if CU[0]=='4': assert M4[a]==0; n=int(M4[a+1]); a+=4
        elif CU[0]=='5': assert w&15==8 and M4[a+1]==0; n=int(M4[a]); a+=2
        else: n=-1
        assert M4[a]==0x41714 and M4[a+2]==0x8181c and M4[a+5]==0x41808 and M4[a+6]==5; c=int(M4[a+7])>>18&0x7ff; r=tuple(int(x) for x in M4[a+8:a+8+c]); assert M4[a+8+c]==0x41808 and M4[a+9+c]==0 and M4[a+10+c]==0x20000; ad=int(M4[a+3]); tot=sum((v>>24)+1 for v in r); b=None
        if n>0 or n<0 and ad+0x30000000>=base and M4[a+4]==0x11 and ad+0x30000000<base+DN: o=ad+0x30000000-base; b=mem[o:o+2*tot]
        if n>0: assert tot==3*n
        K[s]=(ad,int(M4[a+4]),r,n,b)
    return K
hd,tb,ct,mem,rm=O[:5]; O=O[5:]; stamps(rm,'quiet'); Q0=lists(tb,mem); h=struct.unpack('>8I',hd[:32]); print(name,'quiet: line',h[:5],'nothing left',sum(v is None for v in Q0.values()),'lists',sum(isinstance(v,tuple) for v in Q0.values()),'bytes %x'%(struct.unpack('>4I',ct)[2]-sc.used)); tot=collections.Counter(); err=0; FS={e[0]>>5:k for k,f in enumerate(sc.F) for e in f}; EF=collections.Counter()
for k in range(N):
    if len(O)<5+3+2: print('trial',k,'missing'); break
    hd,tb,ct,mem,rm=O[:5]; O=O[5:]; stamps(rm,k); h=struct.unpack('>8I',hd[:32]); K=lists(tb,mem); assert hd[0x80:0xd0]==sc.cam,(k,'camera in the memory is another one'); tot['line '+str(tuple(x-pic if i<2 else x for i,x in enumerate(h[:3])))]+=1; tot['state %d'%h[2]]+=1; tot['notes']+=h[3]
    for s in slots:
        a,b=Q0[s],K[s]
        if b=='late': tot['never finished']+=1; err+=W_[k][0]>0 and h[2]!=2; print('trial',k,W_[k],'WRONG: the word of surface',s,'never came') if W_[k][0]>0 and h[2]!=2 and err<8 else 0; continue
        if a=='late': tot['quiet run had no word']+=1; continue
        if (a is None)!=(b is None) and not (b and b[3]==0): err+=1; print('trial',k,W_[k],'slot',s,'quiet',a and a[:2],'now',b and b[:2]) if err<8 else 0; EF[k,FS[s]]+=1
        elif a and b[3]!=0 and a[4]!=b[4]: err+=1; print('trial',k,W_[k],'slot',s,'another list') if err<8 else 0; EF[k,FS[s]]+=1
        elif b and b[3]==0 and a!=b: tot['whole list in the table']+=1
    for i,st in enumerate(STS):
        (Lb,*_),MM=O[0],O[1]; O=O[2:]; La=R[i][0]
        for fig,key,j,ia in MM:
            if fig<0: continue
            s=int(key)>>3; x=La[ia]; b=K.get(s); tot['draws']+=1
            if h[2]==2: ok=j>=0 and Lb[j][1:3]==x[1:3] and Lb[j][5]==x[5]; tot['state 2: whole list']+=ok
            elif s in BOTH: ok=j>=0 and Lb[j][1:3]==x[1:3] and Lb[j][5]==x[5]; tot['both sides: whole list']+=ok
            elif s not in K: ok=j>=0 and Lb[j][1:3]==x[1:3] and Lb[j][5]==x[5]
            elif j<0: ok=b is None or b=='late'; tot['left out']+=1; tot['MISSING (word never came)']+=b=='late'
            else:
                y=Lb[j]; wh=y[1:3]==x[1:3] and y[5]==x[5]
                if wh and not (isinstance(b,tuple) and b[3]==0): tot['whole list']+=1; ok=True
                else: ok=isinstance(b,tuple) and y[1:3]==(b[0],b[1]) and sum((v>>24)+1 for v in y[5])==sum((v>>24)+1 for v in b[2]); f=0; tot['through the table' if y[5]==b[2] and y[0]+0x0>=base and 0 else 'short list']+=1
                if not wh:
                    for v in y[5]: ok&=(v&0xffffff)==f; f+=(v>>24)+1
            if not ok: err+=1; print('WRONG LIST trial',k,W_[k],'step',st,'draw',ia,j,'slot',s,x[1:3],Lb[j][1:3] if j>=0 else None,b and b[:2]) if err<8 else None
    I=O[0]; O=O[1:]; tot['instructions/1M']+=int(I[:,0].sum())//1000000 if k==N-1 else 0; tot['open at the end']=int(I[0][4])
print('wrong surfaces (trial, figure):',dict(EF),[''.join(x if x!='d' else '<%d>'%y for x,y in l) for l in SHOW[min(k for k,_ in EF)]] if 'only' not in opt else '') if EF else 0; print([l.strip() for l in L if 'arrived in the table' in l]); print('trials',N,'good comparisons',sum(l.startswith('good') for l in L),'of',2*N,'result',rc,dict(tot),'errors',err); print('STAMPS',dict(SP),[l.strip() for l in L if 'stamps' in l]); sys.exit(1 if rc or err or bad or SP['no or wrong stamp'] or SP['other words different'] else 0)
