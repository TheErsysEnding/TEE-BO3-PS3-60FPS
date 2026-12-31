"""noshort1.py: price (pass model) of the new programs when the shortener leaves them alone (table value 2 or no shortener), against the game's own ones"""
from lib import *; import importlib, cyc
T=templates(); g=importlib.import_module('fx2gen'); E=((.107747,0,9.28104,9.28104),1,(.486666,.681025,.805775)); n=(3.9375,.0015625); J=[]; K=[]
for t in ROLE:
    q=T[t]; k=(128,0,0,0); a=nums(t,(0,)*4,k,(0,1,0,1),(0,)*4,*E,n); old=fill(q.prog,q.con,a); p,c=g.assemble(t); b=nums(t,(0,1.,1.,float(BL[t]<2)),k,(0,1,0,1),(0,)*4,*E,n); new=fill(p,[(i,0,x) for i,x in c.items()],b)
    print('%s passes: old %.0f, new without the shortener %.0f'%(t,cyc.cycles(old),cyc.cycles(new)))
