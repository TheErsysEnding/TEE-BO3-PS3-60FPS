import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,pickle; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from dump import *
S=Snap('r20c'); M,TC=pickle.load(open('mats.pkl','rb'))
def nm(im):
    w=S.words(im,14)
    for x in w[::-1]:
        x=int(x)
        if 0x30000000<=x<0x3a000000 and S.ok(x,60):
            t=S.cs(x,80)
            if len(t)>2 and all(32<ord(c)<127 for c in t): return t
    return None
for a in (0x1659fc0,0x1659ff8,0x165a068,0x13d1860): print('%x'%a,S.rd(a,56).hex(' ',4),nm(a))
H=collections.defaultdict(collections.Counter); IM={}
for m in M:
    p=''; T=[]
    for h,b in m['tex']:
        im=struct.unpack_from('>I',b,12)[0]; fl=b[4:8].hex()
        if h<=p or not (0x13d0000<=im<0x1670000): break
        p=h; IM.setdefault(im,nm(im)); T.append((h,im)); H[h][IM[im] if IM[im] and IM[im][0]=='$' else 'own']+=1
    m['T']=T
print(len(IM),'images')
print(collections.Counter(n for n in IM.values() if n and n[0]=='$'))
for h,c in sorted(H.items(),key=lambda q:-sum(q[1].values()))[:40]: print(h,sum(c.values()),dict(c.most_common(8)))
pickle.dump((M,IM),open('mats2.pkl','wb'))
