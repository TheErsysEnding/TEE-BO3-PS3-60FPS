"""picdz.py [frame ...] [kind=exact|flr] [half] [base=game|fx4]: the recorded pictures calculated twice: A = programs of the game (or fx4gen) with the depth copy, B = programs of dz4gen.py, step 23 left out, unit 1 of step 36 = the depth buffer.
half: the simulator hands out 8 bit textures as half floats"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post/dz']
import pics; from pics import *; import importlib
opt=dict(a.split('=') for a in A if '=' in a); FR=[int(a) for a in A if a.isdigit()] or [2,3]; G=importlib.import_module(opt.get('gen','dz4gen'))
if hasattr(G,'KIND'): G.KIND[0]=opt.get('kind','exact')
UN={'1a20':'01260000','1a24':'0001a529','1a28':'10010303','1a2c':'80060000','1a30':'0000aae4','1a34':'01014000','1a38':'03c002d0','1844':'00101400'}
def one(k):
    M=marks(k); H=list(M); L=[]; a=[]; b=[]
    for h in H:
        t,v,m,c=M[h]; p,con=G.assemble(t); m=m[:2]+(2.0 if m[2]==1 else m[2],) if 'gun' not in A else m; w=dict(v); w[0]=(w[0][0],)+m; L.append((fill(p,[(i,0,P) for i,P in con.items()],w),9))
    if opt.get('base')=='fx4':
        F=importlib.import_module('fx4gen'); LA=[]
        for h in H: t,v,m,c=M[h]; p,con=F.assemble(t); w=dict(v); w[0]=(w[0][0],)+m; LA.append((fill(p,[(i,0,P) for i,P in con.items()],w),9))
        a=None
    O=finish(L)
    for h,(q,r) in zip(H,O): a.append((open(FX+'fp%d/%s.fp'%(k,h),'rb').read(),8)); b.append((q,r))
    for L_,n in ((a,'x/pzA.blob'),(b,'x/pzB.blob')):
        with open(HERE+n,'wb') as f:
            f.write(struct.pack('>I',len(L_)))
            for p,r in L_: f.write(struct.pack('>4I',0,max(r,2)<<24|0x400,len(p)//16,1)+p)
    U=json.load(open(HERE+'x/u1.json'))['frame%d'%k]; s=' '.join('-set 36:%d-%d:%s=%s'%(p,q,x,y) for p,q in U for x,y in UN.items())
    print(wsl(r'cd @BO3_WSL@/build/wf2/post/sim && ./rsxsim ../../../../logs/snap/frame%d/frame.cmd -t 3 %s -fpblob ../dz/x/pzA.blob ../dz/x/pzB.blob -skip 23:* %s %s'%(k,'-half8 '+opt['half'] if 'half' in opt else '',s,opt.get('more','')))[int(opt.get("tail","-3500")):])
for k in FR: print('==== frame',k); one(k)
