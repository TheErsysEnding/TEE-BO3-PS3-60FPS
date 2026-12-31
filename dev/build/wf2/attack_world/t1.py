import sys; from fr import *
F=Fr(sys.argv[1]); print(['%x'%x for x in F.h],[(hex(a),hex(n)) for a,n,o in F.B]); H=F.starts(); print([hex(x) for x in H]); s=best(F); print('best',hex(s))
# main stream around the jumps into the list of the sun maps
last=[]; k=0; P=0
for st,a,me,V,d in steps(F,s):
    x='%d %08x %s %s'%(st,a,me if isinstance(me,str) else '%x'%me,' '.join('%x'%v for v in V[:6])); last.append(x); last=last[-14:]
    if me in (0x60,0x64,0x68,0x6c,0x1d6c,0x1d70,0x1d74) and k<40: print('SEM',x); k+=1
    if st==8 and P==0: P=1; print('\n'.join(last)); print('---- step 8 begins')
    if P and P<60 and st==8: P+=1; print(x)
