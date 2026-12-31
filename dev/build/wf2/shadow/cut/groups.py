"""groups.py rec: the models in the shadow maps that are entities (drawn with a placement of their own that is worked out anew in every picture): surfaces, triangles, in which maps; which groups give 12 lists with 7,924 triangles?"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1] if len(sys.argv)>1 else 'frame2'; m=M(rec); F=lambda x: np.frombuffer(np.asarray(x).astype('>u4').tobytes(),'>f4')
G=collections.defaultdict(lambda: collections.defaultdict(list)); last=None; mp=-1; names=[]
for o in draws(m,(8,9)):
    if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
    g=o.G; n=sum(c for f,c in o.R); mat=(o.step,g.get(0x210,0),g.get(0x194,0),g.get(0x208,0),o.C[372:376].tobytes())
    if mat!=last: mp+=1; last=mat; names.append('%d'%o.step)
    P=F(o.C[376:380]).reshape(4,4); G[tuple(np.round(P.reshape(-1),2))][mp].append((n//3,hex((g.get(0x181c,0)&0x7fffffff)+2*o.R[0][0]),o.vp))
print(rec,'maps in order (step):',names)
# world place = placement relative to something: print groups which appear in a lamp
S=[]
for k,v in G.items():
    big={q:[x for x in w if x[0]*3>=64] for q,w in v.items()}; S.append((sum(len(w) for w in big.values()),sum(x[0] for w in big.values() for x in w),{q:(len(w),sum(x[0] for x in w)) for q,w in big.items()},k[12:15]))
L=[s for s in S if any(names[q]=='9' for q in s[2])]
print('models in lamp maps:',len(L)); [print(s) for s in sorted(L,key=lambda s:-s[1])[:40]]
import itertools
T=[(s[0],s[1],s[2],s[3]) for s in S if s[0]]; hit=[t for t in T if t[0]==12]; print('groups with 12 surfaces:',hit[:10])
for r in (1,2):
    for c in itertools.combinations(T,r):
        if sum(x[0] for x in c)==12 and sum(x[1] for x in c)==7924: print('EXACT',c)
