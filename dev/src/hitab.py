"""hitab.py approaches name [variants] [aim=1] [bursts=5]: what does a hit cost, tested in pairs. The single zombie walks towards the player, five short bursts per approach; from burst to burst one thing is switched
off and on again (A B A B A, next approach B A B A B), so both states are measured at the same distance in the same view. The player aims with L1 and is turned back to the zombie before every burst.
marks = marks not drawn | blood = no effect at the hit place | fx = no new effects at all | hud = cg_draw2D off | none = nothing is switched (shows the noise)"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from hitwalk import *; import random,math
from scrhash import h as HASH
N=int(ARG[0]); name=ARG[1]; VAR=ARG[2].split(',') if len(ARG)>2 else ['marks','blood','fx','hud']; AIM=int(ARG[3]) if len(ARG)>3 else 1; K=int(ARG[4]) if len(ARG)>4 else 5; W=640
F=open('@BO3@/build/patch/%s.elf'%('zm_all9' if 'bo3zm0' not in os.environ.get('BUILD','bo3zm18m') else '../bo3zm0l'),'rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',F,a-0x10000)[0]
FX,RET0,HIT=0x28b3d0,0x14d3c,0x284b18; assert (word(RET0),word(RET0+4),word(HIT))==(0x38600000,0x4e800020,0x40820014)
f=ftp(); z=one(f)
def r32s(L): a=send(f,'; '.join('r32 %x 1'%x for x in L),12,1); M=dict((int(x,16),int(y,16)) for x,y in re.findall(r'^([0-9a-f]{8}): ([0-9a-f]{8})',a,re.M)); return [M[x] for x in L]
MD,HUD=[x+8 for x in r32s([0x16f9580,0xf842b4])]; c=r32s([MD-8,HUD-8,MD,HUD,FX,HIT]); assert c==[HASH('fx_marks_draw'),HASH('cg_draw2D'),0x1000000,0x1000000,word(FX),word(HIT)],[hex(x) for x in c]
SW={'none':('',''),'marks':('w32 %x 0'%MD,'w32 %x 1000000'%MD),'hud':('w32 %x 0'%HUD,'w32 %x 1000000'%HUD),'blood':('code %x 60000000'%HIT,'code %x %08x'%(HIT,word(HIT))),'fx':('code %x %08x'%(FX,0x48000000|(RET0-FX)&0x3fffffc),'code %x %08x'%(FX,word(FX)))}
L1=0x400 if AIM else 0; keys=lambda b: hold.cmd(f,b); send(f,'w32 25e2190 0; w32 25dd4b0 0; r32 25e2190 1',10,1); install(f,z); X=[]; D={v:[] for v in VAR}; POS=[None]; EX={}      # EX: further commands right before burst number k (used by fxt.py)
def pos():
    a=send(f,'r32 %x 3'%(E+SE*z+432),10,1); return coords(a)
def coords(a): m=re.findall(r'^%08x: ((?:[0-9a-f]{8} ?){3})'%(E+SE*z+432),a,re.M)[-1]; return [struct.unpack('>f',bytes.fromhex(x))[0] for x in m.split()]
def approach(var,first):
    """first: state of the first burst (1 = normal). Returns the pictures of every burst and pause"""
    P=POS[0] or pos(); side=1 if P[0]<1130 else 0; x,y=((857,-5331),(1400,-5335))[side];      # two places where the figure stood for a long time without the map killing it (it checks every 3 s whether the player is in the allowed area)
    yaw=math.degrees(math.atan2(P[1]-y,P[0]-x)); d=abs(P[0]-x)
    tp=lambda k: 'tp %.0f %.0f 128 %d %.0f'%(x,y,round(math.degrees(math.atan2(14,max(70,d-60*(.65+k*2*W/1000))))),yaw); order=[first^(k&1) for k in range(K)]
    t='w32 %x 7fff7fff; %s; %s; wait 300; %s; wait 350; w32 %x 0; '%(E+SE*z+540,tp(0),CLIP,keys(L1),RING)
    for k,s in enumerate(order): t+=EX.get(k,'')+(SW[var][s]+'; ' if SW[var][s] else '')+'%s; wait %d; %s; %swait %d; '%(keys(L1|0x800),W,keys(L1),tp(k+1)+'; ' if AIM==2 and k<K-1 else '',W)
    t+=(SW[var][1]+'; ' if SW[var][1] else '')+keys(0)+'; dump %x 4020; r32 %x 3'%(RING,E+SE*z+432)
    a=send(f,t,25,1,.65+K*2*W/1000+.4); assert 'done ' in a and not a.startswith('KEINE'),a[-200:]; POS[0]=coords(a); time.sleep(.4); q=get(f,T+'tee_dump.bin'); n=struct.unpack('>I',q[:4])[0]
    R=[struct.unpack('>8I',q[32+32*(i%512):64+32*(i%512)]) for i in range(max(0,n-511),n)]; dt,hit,shot=table(R); B=[]
    for i in shot:
        if B and i-B[-1][-1]<=16: B[-1].append(i)
        else: B.append([i])
    return R,dt,hit,B,order,d,side,n
def off_all(): send(f,'; '.join(x for v in SW.values() for x in v[1:] if x)+'; '+keys(0),10,1); off(f)
if __name__=='__main__':
    try:
        for i in range(N):
            for var in random.Random(i).sample(VAR,len(VAR)):
                R,dt,hit,B,order,d,side,n=approach(var,(i+1)%2); X.append((var,order,side,R)); hs=set(hit)
                ok=len(B)==K; fire=[np.mean(dt[b[0]-1:min(len(dt),b[-1]+5)]) for b in B]; pause=[np.mean(dt[b[-1]+12:(B[k+1][0]-2 if k+1<len(B) else b[-1]+34)]) for k,b in enumerate(B)]; hb=[sum(1 for q in hs if b[0]<=q<=b[-1]+3) for b in B]
                if ok:
                    for k in range(1,K-1): g=1 if order[k]==0 else -1; D[var].append((g*(fire[k]-(fire[k-1]+fire[k+1])/2),g*(pause[k]-(pause[k-1]+pause[k+1])/2),fire[k]-pause[k]))
                print('%d %-5s Seite %d %3.0f Bilder %3d  %s'%(i+1,var,side,d,n,'  '.join('%s%.1f/%.1f %d:%d'%('' if s else '*',a,b,q,len(z_)) for s,a,b,q,z_ in zip(order,fire,pause,hb,B)))+('' if ok else '  -- %d Salven'%len(B)),flush=True)
                p=r32s([0x18c4308]) if n<200 else None
                if p: print('wenig Bilder, Zustand der Figur %08x'%p[0])
    finally:
        off_all(); f.quit(); json.dump(X,open('@BO3@/logs/hitab_%s.json'%name,'w'))
    print('%-6s %22s %22s %22s'%('aus','im Feuer','in den Pausen','nur Treffer-Anteil'))
    for v in VAR:
        p=np.array(D[v],float); p=p[~np.isnan(p).any(1)]
        if len(p)>1: g=lambda q:'%+.2f +- %.2f ms'%(q.mean(),q.std(ddof=1)/len(q)**.5); print('%-6s %22s %22s %22s  (%d Paare, Aufschlag im Feuer %.2f)'%(v,g(p[:,0]),g(p[:,1]),g(p[:,0]-p[:,1]),len(p),p[:,2].mean()))
