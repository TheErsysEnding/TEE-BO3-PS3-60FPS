"""desat2.py: every reader of the material constant 'desaturation' (hash 5daffd11): arguments of all techniques of all technique sets (pixel and vertex), all snapshots; which components the pixel programs read; places of the hash in the executable"""
from lib import *; import snapmem, fpdis, re
from dump import assets
for sn in ('r20c','fire','r20'):
    S=snapmem.Snap(sn); u=S.u32; TS=u(0x14f2780+24*9); n=u(0x14f2780+24*9+8); C=collections.Counter(); VC=collections.Counter(); tot=0; seen=set()
    for i in range(n):
        t=TS+0xa0*i; 
        for ty in range(37):
            te=u(t+12+4*ty)
            if not 0x10000<=te<0x40000000 or te in seen: continue
            seen.add(te); np_=u(te+4)&0xffff
            if np_>8: continue
            for p in range(np_):
                a=te+8+40*p
                try: b=S.rd(a,40)
                except Exception: continue
                cnt=sum(b[12:16]); ar=struct.unpack('>I',b[36:40])[0]; ps=struct.unpack('>I',b[8:12])[0]
                if not 0x10000<=ar<0x40000000: continue
                for k in range(cnt):
                    g=S.rd(ar+8*k,8); tot+=1
                    if g[0]==1 and g[4:8]==bytes.fromhex('5daffd11'): C[(S.cs(u(ps),80), 'pixel' if g[1]==1 else 'vertex', struct.unpack('>H',g[2:4])[0])]+=1
                    elif g[4:8]==bytes.fromhex('5daffd11'): VC[(g[0],g[1])]+=1
    print(sn,len(seen),'techniques',tot,'arguments',dict(C),'other kinds',dict(VC))
S=snap(); 
for x in assets(S):
    if not x['name'].startswith('effect_simple.hlsl#'): continue
    fxlib.load(S,x); old=S.rd(x['data'],x['total']); t=fxlib.Tpl(old+bytes(32),1); O,K,R=fpdis.dec(t.prog,3000); pl={p:c for c,d,P in t.con for p in P if c==0}; rd=[]
    for l in O:
        q=int(l[:3],16)
        if q+1 in pl: rd.append(re.sub(r'\{[^}]*\}','{d}',l[4:]))
    print(x['name'],'reads of number 0:',rd)
# materials that have the constant but are drawn with other programs too
E=open('@BO3@/input/EBOOT.elf','rb').read(); h=bytes.fromhex('5daffd11'); k=E.find(h); L=[]
while k>=0: L.append(hex(k)); k=E.find(h,k+1)
print('hash as data in the executable at file offsets',L)
W=np.frombuffer(E[:len(E)&~3],'>u4'); i=np.nonzero((W&0xffff)==0x5daf)[0]; j=np.nonzero((W&0xffff)==0xfd11)[0]; i2=np.nonzero((W&0xfc1fffff)==(0x3c000000|0x5db0))[0]; i1=np.nonzero((W&0xfc1fffff)==(0x3c000000|0x5daf))[0]; print('lis 5daf / 5db0 at',[hex(4*int(x)) for x in i1],[hex(4*int(x)) for x in i2],'low half fd11 in',len(j),'words')
