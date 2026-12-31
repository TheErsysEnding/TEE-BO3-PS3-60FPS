"""spetime.py: time of the shortener on the SPE for the effect programs of the recorded pictures, in the order of the draws (one record per change, as the game writes them):
old programs, material marks (version 20), marks per draw with fx3gen and fx4gen; with the shortener of version 19 (build/spe2) and with the one that keeps finished programs (build/spe4 = fpo_spuk.c)"""
import sys, re; ARG=sys.argv; sys.argv=["x"]
import pics, importlib; from pics import *
MKT={}
def seq(k):
    O=[]
    for l in open(FX+'cnt/frame%d.txt'%k):
        q=l.split()
        if q[0]!='36': continue
        c=[int(x) for x in q[7:11]]; O.append((q[3],c[0]+c[2]==0,c[0]+c[1]==0))
    return O
wsl('mkdir -p /tmp/fxspe && cd @BO3_WSL@/build && for d in spe2 spe4; do [ -f /tmp/fxspe/simtest_$d ] || gcc -O1 -w -I../src/spe -o /tmp/fxspe/simtest_$d ../src/spe/simtest.c $d/sim.c -lm; done')
for k in (2,3):
    I=pickle.load(open(FX+'x/id%d.pkl'%k,'rb')); MK=json.load(open(FX+'x/mk%d.json'%k))['marks']; S=seq(k); V={}
    def rec(L):
        o=[]
        for x in L:
            if not o or o[-1]!=x: o.append(x)
        return o
    ok=lambda h:h in I and I[h][0] in G.ROLE
    TT=templates(); V['old']=[(fill(TT[I[h][0]].prog,[(i,0,P) for i,(_,_,P) in enumerate(TT[I[h][0]].con)],I[h][1]) if ok(h) else open(FX+'fp%d/%s.fp'%(k,h),'rb').read(),h) for h in rec([h for h,_,_ in S])]
    for g,per in () if len(ARG)>1 and ARG[1]=='old' else (('fx3gen',0),('fx3gen',1),('fx4gen',0),('fx4gen',1)):
        X=importlib.import_module(g); P=[]
        for h,one,hard in rec([(h,one if per else None,hard if per else None) for h,one,hard in S]):
            if not ok(h): P.append((open(FX+'fp%d/%s.fp'%(k,h),'rb').read(),h)); continue
            t,v=I[h]; m=MK.get(h,[0,0]); w=0. if BL[t]==2 else -1. if per and hard else 1.; z=float(bool(m[1]) or bool(per and one)); p,con=X.assemble(t); q=dict(v); q[0]=(q[0][0],float(m[0]) if 'k' in X.ROLE[t] else 1.,z,w); P.append((fill(p,[(i,0,x) for i,x in con.items()],q),h))
        V[g+(' marks per draw' if per else ' marks of the material')]=P
    for n,P in V.items():
        with open(HERE+'x/st.blob','wb') as f:
            f.write(struct.pack('>I',len(P)))
            for p,h in P: f.write(struct.pack('>4I',36<<24,8<<24|0x400,len(p)//16,1)+p)
        o=[]
        for d in ('spe2','spe4'):
            r=wsl('cd @BO3_WSL@/build && %s D=%s /tmp/fxspe/simtest_%s wf2/post/dz/x/st.blob /tmp/fxspe/out.blob | tail -1'%('KEY=1' if 'key' in ARG else '',d,d)); m=re.search(r'(\d+) Programme, (\d+) gekuerzt, (\d+) \S+, (\d+) Fehler; Takte im Mittel \d+ = ([\d.]+) us',r); o.append('%s %5.1f us x %s = %.2f ms (errors %s)'%('version 19' if d=='spe2' else 'keeps programs',float(m[5]),m[2],float(m[5])*int(m[2])/1000,m[4]) if m else r[-200:])
        print('frame%d %-32s records %3d different %3d units %.0f | %s'%(k,n,len(P),len({p for p,_ in P}),sum(len(p)//16 for p,_ in P)/len(P),' | '.join(o)))
