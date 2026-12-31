import sys, glob, struct; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fpload']
from fpdis import dec
n=0
for f in glob.glob('fp/*.fp'):
    b=open(f,'rb').read(); L,K,R=dec(b)
    B=[l for l in L if any(' '+k+' ' in l for k in ('IF','CAL','LOOP','REP','RET','BRK'))]
    if B: n+=1; print(f,len(L),B[:4])
print('programs with branches in frame1:',n)
