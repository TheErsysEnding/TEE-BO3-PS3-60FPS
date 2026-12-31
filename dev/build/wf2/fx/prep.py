"""prep.py hash[,hash] [marks y z] [frame]: my finished program for one draw, passes by the model of post (build/wf2/post/cyc.py), and the text"""
import sys,importlib.util as iu,pickle; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src','@BO3@/build/wf2/post']
sp=iu.spec_from_file_location('pcyc','@BO3@/build/wf2/post/cyc.py'); pc=iu.module_from_spec(sp); sp.loader.exec_module(pc)
from fxlib import *; import cmp1,fxgen,fpdis,cyc
if __name__=='__main__':
    H=A[0].split(','); mk=(int(A[1]),int(A[2])) if len(A)>2 else (1,1); k=int(A[3]) if len(A)>3 else 3
    I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); I={h:v for h,v in I.items() if any(h.startswith(x) for x in H)}; N=cmp1.news(I,mk)
    for h in N:
        print('=====',h,I[h][0]); print(pc.report(N[h])); L=fpdis.dec(N[h])[0]; print('\n'.join(L)); print('mine',cyc.cycles(N[h]))
