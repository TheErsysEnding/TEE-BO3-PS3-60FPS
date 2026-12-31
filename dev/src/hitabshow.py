"""hitabshow.py name ...: evaluates the stored runs of hitab.py: time of a burst minus the pauses around it, separately for bursts that hit the zombie (at least 4 hits) and bursts that only hit walls (no hit), for each state and side"""
import sys,json; A=sys.argv[1:]
import numpy as np
D={}; PA={}
for nm in A:
    for var,order,side,R in json.load(open('@BO3@/logs/hitab_%s.json'%nm)):
        t=[r[0] for r in R]; dt=[((b-a)&0xffffffff)/79800. for a,b in zip(t,t[1:])]; hp=[r[2]>>16 for r in R]; am=[r[1]&0xffff for r in R]; hit={i for i in range(1,len(R)) if hp[i]<hp[i-1]}; B=[]
        for i in range(1,len(R)):
            if am[i]!=am[i-1]:
                if B and i-B[-1][-1]<=16: B[-1].append(i)
                else: B.append([i])
        if len(B)!=len(order): continue
        fire=[np.mean(dt[b[0]-1:min(len(dt),b[-1]+5)]) for b in B]; pause=[np.mean(dt[b[-1]+12:(B[k+1][0]-2 if k+1<len(B) else b[-1]+34)]) for k,b in enumerate(B)]; hb=[sum(1 for q in hit if b[0]<=q<=b[-1]+3) for b in B]
        for k in range(len(B)):
            around=pause[k] if k==0 else (pause[k]+pause[k-1])/2; c='Treffer' if hb[k]>=4 else 'Wand' if hb[k]==0 else None
            if c and not np.isnan(fire[k]-around): D.setdefault((c,side,'normal' if order[k] else var),[]).append(fire[k]-around)
            if not np.isnan(pause[k]): PA.setdefault((side,'normal' if order[k] else var),[]).append(pause[k])
V=sorted({k[2] for k in D}-{'normal'}); g=lambda q:'%+.2f +- %.2f (%d)'%(np.mean(q),np.std(q,ddof=1)/len(q)**.5,len(q)) if len(q)>1 else '-'
print('Aufschlag einer Salve gegen die Pausen daneben, ms'); print('%-18s'%''+''.join('%22s'%v for v in ['normal']+['ohne '+x for x in V]))
for c in('Treffer','Wand'):
    for s in(1,0,None): print('%-18s'%(c+(' Seite %d'%s if s is not None else ' beide'))+''.join('%22s'%g(sum((D.get((c,q,v),[]) for q in((0,1) if s is None else (s,))),[])) for v in ['normal']+V))
print('Pausen ms         '+''.join('%22s'%' / '.join('%.2f'%np.mean(PA.get((s,v),[np.nan])) for s in(1,0)) for v in ['normal']+V))
