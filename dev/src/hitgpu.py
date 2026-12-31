"""hitgpu.py [blocks] [modes]: how long does the graphics chip work per picture while the single zombie is shot at?  modes none,hit,nofx (without new effects), both places; 1 s each, position of the chip every 200 us (command rsx of the plugin)"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from timeline import *; import math,rsxs
N=int(ARG[0]) if ARG else 2; MO=ARG[1].split(',') if len(ARG)>1 else ['none','hit','nofx']; EF=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',EF,a-0x10000)[0]; FX,RET0=0x28b3d0,0x14d3c; HB=0x284b18; OFF={'nofx':'code %x %08x; '%(FX,0x48000000|(RET0-FX)&0x3fffffc),'noblood':'code %x 60000000; '%HB,'nomarks':'w32 25fcf90 0; '}; ON='code %x %08x; code %x %08x; w32 25fcf90 1000000'%(FX,word(FX),HB,word(HB))
f=ftp(); z=one(f); send(f,'w32 25e2190 0; w32 25dd4b0 0',10,1); h=hold.cmd(f,0xc00); l=hold.cmd(f,0x400); o=hold.cmd(f,0); HP=E+SE*z+540; R={}
def pos():
    a=send(f,'r32 %x 3'%(E+SE*z+432),10,1); return [struct.unpack('>f',bytes.fromhex(x))[0] for x in re.search(r'^[0-9a-f]{8}: ((?:[0-9a-f]{8} ?){3})',a,re.M)[1].split()]
def total(name):
    S=rsxs.load(name); K=collections.Counter()
    for a,b in zip(S,S[1:]): K[rsxs.kind(a[1],a[2],a[4])]+=b[0]-a[0]
    return K,S[-1][0]-S[0][0]
import collections
ST={}; NM=lambda k:'keine' if not k else ('Anfang ' if (k-1)%2==0 else 'Ende ')+(rsxs.NAMES[k-1>>1] if k-1>>1<len(rsxs.NAMES) else str(k))
for i in range(N):
    for m in (MO if i%2==0 else MO[::-1]):
        for k in range(2):
            Q=pos(); s=1 if Q[0]<1130 else 0; x,y=((857,-5331),(1400,-5335))[s]
            a=send(f,OFF.get(m,'')+'w32 %x 7fff7fff; tp %d %d 128 2 %.0f; %s; wait 250; %s; wait 350; '%(HP,x,y,math.degrees(math.atan2(Q[1]-y,Q[0]-x)),CLIP,l)+('' if m=='none' else h+'; ')+'gpu 1; wait 250; r32 %x 1; mark a; rsx 5000 200; mark b; r32 %x 1; %s; gpu 0; %s; where'%(HP,HP,o,ON),30,1,3)
            (n0,t0),(n1,t1)=[(int(v[1]),int(v[2])) for v in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; H=[int(v,16)>>16 for v in re.findall(r'^%08x: ([0-9a-f]{8})'%HP,a,re.M)]; time.sleep(.6); d=get(f,T+'tee_dump.bin'); open(rsxs.L+'hg.rsx','wb').write(d); K,ms=total('hg'); ft=(t1-t0)/(n1-n0); R.setdefault((s,m),[]).append((ft,K['arbeitet']/ms*ft,K['SPE']/ms*ft,K['Semaphor']/ms*ft,K['leer']/ms*ft))
            print('Seite %d %-5s Bild %.2f ms, Chip arbeitet %.2f, wartet auf SPE %.2f, Semaphor %.2f, leer %.2f, Schaden %d'%((s,m)+R[(s,m)][-1]+(H[0]-H[-1],)),flush=True)
            S=rsxs.load('hg'); q=ST.setdefault((s,m),[collections.Counter(),0.]); q[1]+=(S[-1][0]-S[0][0])/ft
            for u,v in zip(S,S[1:]):
                if rsxs.kind(u[1],u[2],u[4])!='leer': q[0][u[3]]+=v[0]-u[0]
f.quit(); json.dump([[s,m,dict(q[0]),q[1]] for (s,m),q in ST.items()],open('@BO3@/logs/hitgpu.json','w'))
for (s,m),L in sorted(R.items()): print('Mittel Seite %d %-5s Bild %.2f, arbeitet %.2f, SPE %.2f, Semaphor %.2f, leer %.2f'%((s,m)+tuple(sum(x)/len(L) for x in zip(*L))))
for s in (0,1):
    if (s,'none') not in ST: continue
    M=[m for m in MO if (s,m) in ST]; A={m:{k:v/ST[(s,m)][1] for k,v in ST[(s,m)][0].items()} for m in M}; print('Seite %d, ms je Bild nach Marke: '%s+' '.join('%7s'%m for m in M))
    for k in sorted(set().union(*A.values())):
        v=[A[m].get(k,0) for m in M]
        if max(v)-min(v)>.035 or max(v)>.6: print('  %-34s'%NM(k)+' '.join('%7.2f'%x for x in v))
    print('  %-34s'%'zusammen'+' '.join('%7.2f'%sum(A[m].values()) for m in M))
