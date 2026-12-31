"""mats.py: all materials of the snapshot: which of their textures are one of the built-in one-colour pictures; per texture name of the material and per technique set"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,pickle; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from dump import *
S=Snap('r20c'); u=S.u32; PO={x['pool']:x for x in assets(S)}; e=[int(x) for x in S.words(0x14f2780+24*6,6)]; f=set(); q=e[5]
while q: f.add(q); q=u(q)
TC={}; M=[]
def tech(t):
    if t in TC: return TC[t]
    w=[int(x) for x in S.words(t,12)]; b=S.rd(t+20,8); cnt=sum(b[:4]); L=[]
    for k in range(cnt): a=S.rd(w[11]+8*k,8) if S.ok(w[11],8*cnt) else bytes(8); L.append((a[0],a[1],a[2]<<8|a[3],a[4:]))
    TC[t]=(w[4],w[3],L,w[0]); return TC[t]
for i in range(e[2]):
    a=e[0]+e[1]*i
    if a in f: continue
    w=[int(x) for x in S.words(a,10)]
    if not 0x13bc0a0<=w[6]<0x13d1860: continue
    nt=((w[8] or w[9])-w[7])//24 if w[7] else 0; T=[]
    for k in range(min(max(nt,0),24)):
        b=S.rd(w[7]+24*k,24); im=struct.unpack_from('>6I',b); T.append((b[:4].hex(),b))
    ts=[int(x) for x in S.words(w[6],40)]; ent=S.rd(w[4],40); us={k:ts[3+k] for k in range(37) if ts[3+k] and ent[k]!=255}
    M.append(dict(a=a,name=S.cs(w[0],100) if S.ok(w[0],100) else '?',ts=w[6],tsname=S.cs(ts[0],160) if S.ok(ts[0],160) else '?',tex=T,tech=us))
print(len(M),'materials',len({m['ts'] for m in M}),'technique sets')
for m in M[:3]+[m for m in M if 'zod' in m['name']][:5]:
    print(m['name'],m['tsname']); [print('   ',h,b.hex(' ',4)) for h,b in m['tex']]
pickle.dump((M,TC),open('mats.pkl','wb'))
