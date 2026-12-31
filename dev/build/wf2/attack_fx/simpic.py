"""simpic.py 2 3 [gen=fx2gen|fxgen] [nomarks] [now]: whole recorded pictures in the simulator, the game's finished effect programs replaced by the new ones (after the real shortener), all picture memories compared"""
from lib import *; import importlib, json, time
A=sys.argv[1:]; gn=next((a[4:] for a in A if a.startswith('gen=')),'fx2gen'); g=importlib.import_module(gn); F='@BO3@/build/wf2/fx/'
for k in (2,3):
    if str(k) not in A: continue
    I=pickle.load(open(F+'x/id%d.pkl'%k,'rb')); MK=json.load(open(F+'x/mk%d.json'%k))['marks']; J=[]; O=[]; T=collections.Counter()
    for h,(t,v) in I.items():
        if t not in ROLE: continue
        m=MK.get(h,[0,0]); y=1. if 'f' not in ROLE[t] and 'k' not in ROLE[t] else float(m[0]); z=float(m[1]); w=float(BL[t]<2 and getattr(g,'W',0)); 
        if 'nomarks' in A: y=z=w=0.
        if 'now' in A: w=0.
        p,c=g.assemble(t) if hasattr(g,'assemble') else G0.asm(g.text(t)); u=dict(v); u[0]=(u[0][0],y,z,w); J.append((fill(p,[(i,0,P) for i,P in c.items()],u),8)); O.append((open(F+'fp%d/%s.fp'%(k,h),'rb').read(),8)); T[t,y,z,w]+=1
    blob(J,'x/w_in.blob'); wsl('sh @BO3_WSL@/build/wf2/attack_fx/run.sh short x/w_in.blob x/w_out.blob'); N=unblob('x/w_out.blob'); blob(O,'x/w%d_old.blob'%k); blob(N,'x/w%d_new.blob'%k)
    print('frame%d'%k,gn,len(N),'programs',dict(T)); t0=time.time(); r=wsl('cd @BO3_WSL@/build/wf2/attack_fx && ../fx/sim/rsxsim ../../../logs/snap/frame%d/frame.cmd -t 4 -fpblob x/w%d_old.blob x/w%d_new.blob'%(k,k,k)); print(r[-3500:],'%.0f s'%(time.time()-t0))
