"""show1.py gen [names]: shortened programs of a generator for typical number sets, with the passes of the author's cycle model"""
from lib import *; import importlib, cyc, fpdis
A=sys.argv[1:]; gens=[importlib.import_module(a) for a in A[0].split(',')]; T=templates(); sel=[a for a in A[1:] if a[0]!='-']; v='-v' in A
E=((.107747,0,9.28104,9.28104),1,(.486666,.681025,.805775)); n=(3.9375,.0015625); id_=(0,1,0,1)
SETS=[('plain, both marks',(0,)*4,(128,0,0,0),id_,(0,)*4,1,1),('plain, no marks',(0,)*4,(128,0,0,0),id_,(0,)*4,0,0),('plain, white',(0,)*4,(128,0,0,0),id_,(0,)*4,1,0),('one colour, both',(0,)*4,(8,0,0,0),(0,1,.333333,.333333),(0,)*4,1,1),('levels, both',(0,)*4,(8,0,0,0),(.141991,.83077,.313726,.647059),(0,)*4,1,1),('levels, white',(0,)*4,(8,0,0,0),(.141991,.83077,.313726,.647059),(0,)*4,1,0),('desat+levels, none',(.5,0,0,0),(8,0,0,0),(.141991,.83077,.313726,.647059),(1,0,0,0),0,0)]
J=[];K=[]
for t in sel or ROLE:
    for s,d,k,l,f,w,o in SETS:
        if 'l' not in ROLE[t] and l!=id_: continue
        q=T[t]; J.append((fill(q.prog,q.con,nums(t,d,k,l,f,*E,n)),4)); K.append((t,s,'old'))
        for g in gens:
            p,c=g.assemble(t) if hasattr(g,'assemble') else G0.asm(g.text(t)); J.append((fill(p,[(i,0,x) for i,x in c.items()],nums(t,(d[0],float(w),float(o),float(getattr(g,'W',0) and BL[t]<2)),k,l,f,*E,n)),8)); K.append((t,s,g.__name__))
blob(J,'x/s0.blob'); wsl('sh @BO3_WSL@/build/wf2/attack_fx/run.sh short x/s0.blob x/s1.blob'); O=unblob('x/s1.blob')
for (t,s,g),(p,r) in zip(K,O):
    sh=[]; c=cyc.cycles(p,sh); L=fpdis.dec(p)[0]; print('%s %-20s %-8s instr %2d quads %3d regs %d passes %.2f'%(t,s,g,len(cyc.words(p)),len(p)//16,r,c))
    if v and g!='old':
        for cc,ks,rr in sh: print('      %.2f %d | '%(cc,rr)+' ; '.join(L[q][4:].strip() for q in ks))
