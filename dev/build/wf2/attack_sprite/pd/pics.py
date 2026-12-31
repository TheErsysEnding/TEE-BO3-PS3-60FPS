"""pics.py [gen]: recorded pictures frame2 / frame3 with the programs of fx3gen.py; marks per program from the pixels themselves (cnt/frameN.txt: no pixel with a second picture -> z = 1, no pixel with a soft edge -> w = -1). Prints also the pixels per finished program."""
from lib import *; import importlib, json, collections; G=importlib.import_module(sys.argv[1] if len(sys.argv)>1 and __name__=='__main__' else 'fx3gen'); FX='@BO3@/build/wf2/fx/'
def marks(k):
    I=pickle.load(open(FX+'x/id%d.pkl'%k,'rb')); MK=json.load(open(FX+'x/mk%d.json'%k))['marks']; C=collections.defaultdict(lambda:[0]*4)
    for l in open(FX+'cnt/frame%d.txt'%k):
        q=l.split(); [C[q[3]].__setitem__(j,C[q[3]][j]+int(q[7+j])) for j in range(4)]
    O={}
    for h,(t,v) in I.items():
        if t not in G.ROLE: continue
        c=C[h]; one=c[0]+c[2]==0; hard=c[0]+c[1]==0; w=0 if BL[t]==2 else -1 if hard else 1
        O[h]=(t,v,(1.0 if 'k' not in G.ROLE[t] else float(MK.get(h,[0,0])[0]),float(one),float(w)),c)
    return O
def finish(L,n='x/pic'):
    """[(program, regs)] -> shortened"""
    blob(L,n+'0.blob'); r=wsl('sh @BO3_WSL@/build/wf2/attack_sprite/pd/run.sh short %s0.blob %s1.blob'%(n,n)); O=unblob(n+'1.blob'); assert len(O)==len(L),r; return O
if __name__=='__main__':
    for k in (2,3):
        M=marks(k); H=list(M); L=[]
        for h in H: t,v,m,c=M[h]; p,con=G.assemble(t); w=dict(v); w[0]=(w[0][0],)+m; L.append((fill(p,[(i,0,P) for i,P in con.items()],w),8))
        O=finish(L); a=[]; b=[]
        for h,(q,r) in zip(H,O): a.append((open(FX+'fp%d/%s.fp'%(k,h),'rb').read(),8)); b.append((q,8)); print(k,h,M[h][0],'marks',M[h][2],'pixels',M[h][3],'units',len(a[-1][0])//16,'->',len(q)//16)
        for L_,n in ((a,'x/picA.blob'),(b,'x/picB.blob')):
            with open(HERE+n,'wb') as f:
                f.write(struct.pack('>I',len(L_)))
                for p,r in L_: f.write(struct.pack('>4I',0,8<<24|0x400,len(p)//16,1)+p)
        print(wsl(r'cd @BO3_WSL@/build/wf2/sim && ./rsxsim ../../../logs/snap/frame%d/frame.cmd -t 3 -fpblob ../fx/pd/x/picA.blob ../fx/pd/x/picB.blob | grep "step 36\|step 45.*009c\|023b0000\|RESULT\|  36 "'%k)[-1800:])
