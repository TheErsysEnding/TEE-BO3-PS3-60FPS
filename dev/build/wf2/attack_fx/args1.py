"""args1.py: argument lists of all effect passes: which number / sampler of the pixel program comes from where; is it the same for every technique"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src','@BO3@/build/wf2/fx']; sys.argv=['x']
from snapmem import *; import pickle, struct, collections, fxgen
S=Snap('r20c'); U=pickle.load(open('x/uses_r20c.pkl','rb')); A=collections.defaultdict(collections.Counter)
for x in U:
    c=bytes.fromhex(x['cnt']); n=sum(c[:4]); L=[]
    for k in range(n):
        b=S.rd(x['args']+8*k,8); L.append((b[0],b[1],b[2]<<8|b[3],b[4:].hex()))
    A[x['ps']][tuple(L),x['cnt']]+=1
for p,v in A.items():
    print('==',p,fxgen.ROLE.get(p),len(v),'different lists')
    for (L,c),n in v.items(): print('  ',n,'uses, counts',c); print('     pixel',[(t,d,h) for t,s,d,h in L if s==1]); print('     vertex',[(t,d,h) for t,s,d,h in L if s!=1])
