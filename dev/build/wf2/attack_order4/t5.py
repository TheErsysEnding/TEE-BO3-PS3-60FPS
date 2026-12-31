"""t5.py snap [cur]: mixtures of the job programs of version 3 and 4 in ONE picture, quiet order (nothing depends on the moment): first k bone jobs with program A, the others with program B, extra job with E, drawing jobs with L.
This is what happens when the two job records are switched in the running game while the jobs of a picture are on their way"""
import sys, re; from h4 import *; import skel
A=sys.argv[1:]; opt=dict(a.split('=',1) for a in A if '=' in a); sc=Scene(A[0],'cur' in A); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; STS=[2,13]; V=opt.get('v','4'); rows=skel.rows_of(sc); BC=[]; GARB=int(opt.get('old','0'),16)
for k,f in enumerate(sc.F): nb,mask=skel.bones(f); BC.append(command(fd+f[0][0],len(f),36*len(f),nb,skel.DATA+skel.STEP*k,sc.org,mask))
def data(q): [q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; q.fill(pool+ROOM,144*3800,0x11111111)
def extra(v): cu=AD['cull'+v]; return command(cu,0,16,1,cu,(0,0,0),mark=MARK)
BIN={k:open(opt[k],'rb').read() for k in ('lit4','skin4','cull4') if k in opt}
q=Script(); q.seed(1,0)
for n in ('skin0','skin3','skin4','skin5'): q.img(n,BIN.get(n))
for n in ('lit0','lit3','lit4','lit5'): q.img(n,BIN.get(n),points=PT)
for i,st in enumerate(STS):
    q.fresh(); data(q); q.A(1); [sc.bone(q,'skin0',c) for c in BC]; q.run(0); q.A(0); sc.lit(q,'lit0',st); q.run(0); q.keep(i); q.chip(i,sc.stream(st))
CASES=[(k,a,b,e,l,late) for a,b in ((('3','3'),('4','4'),('3','4'),('4','3'),('0','4'),('4','0')) if V=='4' else (('3','3'),(V,V),('3',V),(V,'3'),('4',V),(V,'4'),('0',V),(V,'0'))) for k in ((0,) if a==b else (1,20)) for e in ('3',V) for l in ('0','3',V) for late in (0,1)]
for k,a,b,e,l,late in CASES:
    q.fresh(); data(q); sc.limits(q); [q.M(AD['cull'+v],BIN.get('cull'+v) or open(H+'bin/cull%s.bin'%v,'rb').read()) for v in '345']; q.M(pool+HEAD,P32(pic-2,pic-2,0,0,0,0,0,0)); q.M(pool+NONEP,P32(GARB)); q.fill(pool+TABLE,0x8000,0x20000); q.A(1); [sc.bone(q,'skin'+(a if i<k else b),c) for i,c in enumerate(BC)]; q.run(0)
    q.M(pool+HEAD+0x80,sc.cam); q.M(pool+HEAD+4,P32(pic))
    def ex(): q.A(1); sc.bone(q,'skin'+e,extra(e)); q.run(0)
    def dr(): q.A(0); [sc.lit(q,'lit'+l,st) for st in STS]; q.run(0); q.keep(4)
    if late: q.D(pool+HEAD,4); 
    if late: dr(); ex()                      # words come after the drawing job: calls of the table
    else: q.D(pool+HEAD,4); ex(); dr()
    for i,st in enumerate(STS): q.op('f',4,st); q.chip(4,sc.stream(st)); q.compare(i,4); q.op('e',4); q.op('c')
O,txt,rc=go(q,sc.regs,'t5'+sc.name,dict(SECS=500,SOFT=1),ok=(0,3,4)); L=[l for l in txt.split('\n') if l.strip()]; open(H+'run/t5.txt','w').write(txt); n=0; res=[]; cur=[]
for l in L:
    if l.startswith('good') or l.startswith('WRONG') and 'draws the same' in l: res.append((l,cur)); cur=[]
    else: cur.append(l)
print('results',len(res),'of',2*len(CASES),'code',rc); bad=0
G=collections.OrderedDict()
for i,(k,a,b,e,l,late) in enumerate(CASES):
    r=res[2*i:2*i+2]; w=[x for x in r if not x[0].startswith('good')]; bad+=bool(w)
    if w: y=[z for x in w for z in x[1]] or [w[0][0]]; G.setdefault((a+'->'+b if a!=b else a,'extra '+e,'draw '+l,'late' if late else 'early'),[]).append((k,re.sub(r'\(processor.*?(instruction \w+).*',r'(\1)',y[0])[:90]))
for k,v in G.items(): print('WRONG',*k,' first k jobs / what:',v)
print('mixtures',len(CASES),'wrong',bad); print('\n'.join(L[-3:])[:600] if len(res)<2*len(CASES) else '')
