"""ranges.py list [n]: spread of the corner numbers in pieces of n triangles of the fixed model draws (how many corners must the job load per piece?)"""
import sys; Q=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from hookbake import *
t=int(Q[0]); n=int(Q[1]) if len(Q)>1 else 512; d=recs(t); S=[]; T=0; al=[0]*16; pa=set()
for r in d:
    w=int(r[600]); p=(int(r[541])+int(r[568]))&0xffffffff
    if not w>>31 or not p>>31: continue
    I=geo(r)[0]; al[w&15]+=1; pa.add(p&15); T+=len(I)//3
    for k in range(0,len(I),3*n): c=I[k:k+3*n]; S.append((int(c.max()-c.min()+1),len(c)//3))
S=np.array(S); print('list',t,'pieces of',n,':',len(S),'triangles',T,'corners loaded',S[:,0].sum(),'largest',S[:,0].max(),'over 1024/2048/4096:',[(int((S[:,0]>x).sum()),int(S[S[:,0]>x,1].sum())) for x in (1024,2048,4096)]); print('index addresses mod 16',al,'positions mod 16',pa)
