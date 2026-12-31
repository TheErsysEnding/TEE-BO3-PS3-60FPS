"""t8.py snap [cur]: nearly full command memory: what do the game's own drawing jobs do, and what do they do with the lists?"""
import sys; from h4 import *; import skel
A=sys.argv[1:]; opt=dict(a.split('=',1) for a in A if '=' in a); sc=Scene(A[0],'cur' in A); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; V=opt.get('v','5'); LT,SK='lit'+V,'skin'+V; NONE=0x20000000|(pool+(TABLE+0x7ffc if V in('5','tall') else NONEP)-0x30000000); STS=[2,13]; rows=skel.rows_of(sc); BC=[]
for k,f in enumerate(sc.F): nb,mask=skel.bones(f); BC.append(command(fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
cu=AD['cull'+V]; CULL=open(H+'bin/cull%s.bin'%V,'rb').read(); EXTRA=command(cu,0,16,1,cu,(0,0,0),mark=MARK); LIM=0x36fb00
q=Script(); q.seed(1,0); [q.img(k,points=PT) for k in ('lit0',LT)]; q.img(SK); q.img('skin0')
def data(q): [q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; q.fill(pool+ROOM,144*3800,0x11111111)
def cnt(x): q.M(fd+0xda268,P32(x))
for i,st in enumerate(STS): q.fresh(); data(q); q.A(1); [sc.bone(q,'skin0',c) for c in BC]; q.run(0); q.A(0); sc.lit(q,'lit0',st); q.run(0); q.keep(i); q.chip(i,sc.stream(st))
X=[0x100000,0x40000,0x20000,0x18000,0x10000,0xc000,0x8000,0x4000,0x2000,0x80,0]
for x in X:
    for how in opt.get('how','orig,own').split(','):
        q.fresh(); data(q); sc.limits(q); cnt(LIM-x)
        if how=='own':
            q.M(cu,CULL); q.M(pool+HEAD,P32(pic-2,pic-2,0,0,0,0,0,0)); q.A(1); [sc.bone(q,SK,c) for c in BC]; q.run(0); q.M(pool+HEAD+0x80,sc.cam); q.M(pool+HEAD+4,P32(pic)); q.A(1); sc.bone(q,SK,EXTRA); q.run(0)
        else: q.A(1); [sc.bone(q,'skin0',c) for c in BC]; q.run(0)
        q.D(fd+0xda268,4); q.D(pool+TABLE,0x8000); q.A(0); [sc.lit(q,LT if how=='own' else 'lit0',st) for st in STS]; q.run(0); q.D(fd+0xda268,4); q.keep(4)
        for i,st in enumerate(STS): q.op('f',4,st); q.chip(4,sc.stream(st)); q.compare(i,4); q.op('e',4); q.op('c')
O,t,rc=go(q,sc.regs,'t8'+A[0],dict(SECS=600,SOFT=1),ok=(0,4)); O=O[2:]; L=[l for l in t.split('\n') if l.startswith('good') or 'WRONG' in l or 'DIFF' in l]; print('\n'.join(l[:230] for l in L if not l.startswith('good'))[:int(opt.get('show','1500'))]); n=0
for x in X:
    for how in opt.get('how','orig,own').split(','):
        a,tb,b=O[:3]; O=O[3:]; T=np.frombuffer(tb,'>u4'); sl=sorted({e[0]>>5 for e in sc.E}); o=[]
        for st in STS: (Lb,*_),MM=O[0],O[1]; O=O[2:]; o.append((len(Lb),int((MM[:,2]<0).sum()),int(((MM[:,2]<0)&(MM[:,0]>=0)).sum())))
        late=sum(int(T[s])==0x20000 for s in sl); print('%8x free %-4s taken by the lists %6x, by the drawing jobs %6x; surfaces without a word %3d; draws / missing (figures) %s'%(x,how,struct.unpack('>I',a)[0]-(LIM-x),struct.unpack('>I',b)[0]-struct.unpack('>I',a)[0],late if how=='own' else 0,o))
print('result',rc)
