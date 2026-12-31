"""hitpair.py rounds [name] [0|1|pred]: the single zombie walks towards the player; in the same approach fire and pause change every 0.9 s, so both are measured in the same view.
Exact time of every picture (tl.S) and the time of the server's send step (record of 5e81c0). 1: the new search of version 18 is switched off and on from approach to approach, pred: the short prediction of version 17 (build/pred_v17.c, loaded live) against the built-in one."""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from hitwalk import *; import hang
C=ARG
n=int(C[0]); name=C[1] if len(C)>1 else 'x'; MO=C[2] if len(C)>2 else '0'; ST=MO!='0'; OLD,NEW=0x7f632e70,None; K=3; W=900
I=[i for i,a in enumerate(sorted((0x5b5dec,0x5e8168,0x5e81c0,0x5b598c,0x1e3d98,0x1e4d48,0x3c73b0,0x3c7730))) if a==0x5e81c0][0]; RQ='r32 %x 3'%(hang.REC+64*I+20)
f=ftp(); z=one(f); send(f,'w32 25e2190 0; w32 25dd4b0 0',10,1); install(f,z); X=[]; P={}; V={}
if MO=='1': NEW=int(re.search(r'5ee854: ([0-9a-f]{8})',send(f,'r32 5ee854 1',10,1))[1],16); assert NEW!=OLD,'Suche ist schon aus'; SW={0:'code 5ee854 %08x'%OLD,1:'code 5ee854 %08x'%NEW}
if MO=='pred':
    import pred; pred.install(f,False,'@BO3@/build/pred_v17.c'); b_,s_=pred.code(False,'@BO3@/build/pred_v17.c'); E_=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); w_=lambda a:pred.struct.unpack_from('>I',E_,a-0x10000)[0]
    SW={1:'code %x %08x; code %x %08x'%(pred.CALL,w_(pred.CALL),pred.COPY,w_(pred.COPY)),0:'code %x %08x; code %x %08x'%(pred.CALL,pred.bl(pred.CALL,s_['h_pmove']),pred.COPY,pred.bl(pred.COPY,s_['h_snap']))}
on=hold.cmd(f,0x800); off_=hold.cmd(f,0)
def approach(side,var):
    S,Q,d=place(f,z,side); t='w32 %x 7fff7fff; %s; %s; wait 650; '%(E+SE*z+540,S,CLIP)
    if ST: t=SW[var]+'; '+t
    t+='w32 %x 0; '%RING+'; '.join('%s; %s; wait %d; %s; %s; wait %d'%(RQ,on,W,RQ,off_,W) for k in range(K))+'; '+RQ
    a=send(f,t,30,1,K*2*W/1000+1); q=[[int(x,16) for x in m.split()] for m in re.findall(r'^%08x: (.*)$'%(hang.REC+64*I+20),a,re.M)]; q=[(c,h<<32|l) for c,h,l in q]
    sv={0:[0,0],1:[0,0]}
    for i,(u,w) in enumerate(zip(q,q[1:])): sv[1-i%2][0]+=w[0]-u[0]; sv[1-i%2][1]+=(w[1]-u[1])/79800
    n_,R=ring(f); dt,h,s=table(R); G={'ohne':[],'Feuer':[],'Treffer':[]}
    for j in range(len(dt)):
        a1=min([j+1-x for x in s if x<=j+1] or [99]); b1=min([j+1-x for x in h if x<=j+1] or [99])
        if a1>24 and j+1<len(R) and not any(0<x-j-1<3 for x in s): G['ohne'].append(dt[j])
        elif b1<=6: G['Treffer'].append(dt[j])
        elif a1<=6: G['Feuer'].append(dt[j])
    return G,sv,d,len(s),len(h),R
try:
    for i in range(n):
        for var in ((1,0) if i%2==0 else (0,1)) if ST else (1,):
            for side in ((1,0) if place(f,z,1)[1][0]<1100 else (0,1)):
                G,sv,d,ns,nh,R=approach(side,var); m={k:np.mean(v) if v else float('nan') for k,v in G.items()}; X.append((var,side,R)); P.setdefault(var,[]).append((m['Treffer']-m['ohne'],m['ohne'],m['Treffer'],m['Feuer']))
                for k in(0,1): v=V.setdefault((var,k),[0,0]); v[0]+=sv[k][0]; v[1]+=sv[k][1]
                print('%d %s Seite %d Abstand %3.0f: ohne %.2f (%d)  Treffer %.2f (%d)  daneben %.2f (%d)  Schuesse %d Treffer %d | Senden je Aufruf ohne %.2f, Feuer %.2f ms'%(i+1,'neu' if var else 'alt',side,d,m['ohne'],len(G['ohne']),m['Treffer'],len(G['Treffer']),m['Feuer'],len(G['Feuer']),ns,nh,sv[0][1]/max(1,sv[0][0]),sv[1][1]/max(1,sv[1][0])),flush=True)
    for var in sorted(P):
        p=np.array([x for x in P[var] if not np.isnan(x).any() or not np.isnan(x[0])]); e=p[:,0]; print('%s: ohne Feuer %.2f ms = %.1f FPS, bei Treffern %.2f ms = %.1f FPS, Unterschied %+.2f +- %.2f ms | Senden ohne %.3f, mit Feuer %.3f ms je Aufruf'%('neu' if var else 'alt',p[:,1].mean(),1000/p[:,1].mean(),p[:,2].mean(),1000/p[:,2].mean(),e.mean(),e.std()/max(1,len(e)-1)**.5,V[var,0][1]/V[var,0][0],V[var,1][1]/V[var,1][0]))
finally:
    off(f); send(f,off_+('; '+SW[1] if ST else ''),10,1); f.quit(); json.dump(X,open('@BO3@/logs/hitp_%s.json'%name,'w'))
