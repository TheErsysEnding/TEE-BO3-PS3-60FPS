import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,pickle; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from dump import *
S=Snap('r20c'); M,IM=pickle.load(open('mats2.pkl','rb')); u=S.u32; C=collections.Counter(); N=collections.Counter(); X=[]
SC=(0x30000000,0x3a000000)
for m in M:
    w=[int(x) for x in S.words(m['a'],10)]; nc=w[5]>>4&63 if w[8] else 0; K={}
    for k in range(nc):
        d=S.rd(w[8]+32*k,32); K[d[:4].hex()]=(d[4:16].split(b'\0')[0].decode('latin1'),struct.unpack('>4f',d[16:]),w[8]+32*k)
    m['K']=K; T=dict(m['T']); g=T.get('6d0a6c98')
    for h,(n,v,a) in K.items(): N[h,n]+=1
    if g: C[IM[g] if IM[g] and IM[g][0]=='$' else 'own', tuple(sorted((n,tuple(round(x,3) for x in v)) for h,(n,v,a) in K.items() if 'gloss' in n.lower()))[:1] if 0 else '']+=1
print(N.most_common(40)); print(C)
gl=[h for (h,n),c in N.items() if n.lower().startswith('glossrange')]; print(gl)
for m in M[:4000:400]:
    if '6d0a6c98' in dict(m['T']): print(m['name'],IM[dict(m['T'])['6d0a6c98']],{n:v for h,(n,v,a) in m['K'].items()})
V=collections.Counter(); 
for m in M:
    g=dict(m['T']).get('6d0a6c98')
    if g and gl and gl[0] in m['K']: V[IM[g] if IM[g] and IM[g][0]=='$' else 'own','x==y' if m['K'][gl[0]][1][0]==m['K'][gl[0]][1][1] else 'x!=y']+=1
print(V); pickle.dump((M,IM),open('mats3.pkl','wb'))
