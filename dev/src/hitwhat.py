"""hitwhat.py rounds name [variants]: WHAT costs time when the single zombie is hit? Every approach fire and pause change every 0.9 s (as in hitpair.py), and from approach to approach one thing is switched off:
normal | marks = bullet marks are not drawn | gun = own weapon not drawn | blood = no effect at the hit place (blood, its marks) | fx = no new effects at all | hud = cg_draw2D off | miss = fire above its head
Everything is switched back at the end of each approach. All five use the game's own ways out (settings, or the branch for a rejected effect)."""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from hitwalk import *; import random
n=int(ARG[0]); name=ARG[1]; VAR=ARG[2].split(',') if len(ARG)>2 else ['normal','marks','blood','fx','hud','miss']; K=3; W=900
F=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',F,a-0x10000)[0]
FX,RET0,HIT=0x28b3d0,0x14d3c,0x284b18; assert (word(RET0),word(RET0+4))==(0x38600000,0x4e800020) and word(HIT)==0x40820014,'%x %x'%(word(RET0),word(HIT))
f=ftp(); z=one(f); send(f,'w32 25e2190 0; w32 25dd4b0 0',10,1)
r32=lambda a: int(re.search(r'^%08x: ([0-9a-f]{8})'%a,send(f,'r32 %x 1'%a,10,1),re.M)[1],16)
MD,HUD,GUN=[r32(x)+8 for x in (0x16f9580,0xf842b4,0xf84314)]; vals={a:r32(a) for a in (MD,HUD,GUN)}; print('Schalter:',' '.join('%08x=%08x'%x for x in vals.items()))
assert all(v==0x01000000 for v in vals.values()),'Schalter stehen anders als erwartet'
from scrhash import h as HASH
assert (r32(MD-8),r32(HUD-8),r32(GUN-8))==(HASH('fx_marks_draw'),HASH('cg_draw2D'),HASH('cg_drawGun')),'das sind nicht die erwarteten Schalter'      # +0 of a setting is its hashed name
assert r32(FX)==word(FX) and r32(HIT)==word(HIT),'Code anders als in der Datei'
SW={'normal':('',''),'miss':('',''),'marks':('w32 %x 0'%MD,'w32 %x 1000000'%MD),'gun':('w32 %x 0'%GUN,'w32 %x 1000000'%GUN),'hud':('w32 %x 0'%HUD,'w32 %x 1000000'%HUD),
    'blood':('code %x 60000000'%HIT,'code %x %08x'%(HIT,word(HIT))),'fx':('code %x %08x'%(FX,0x48000000|(RET0-FX)&0x3fffffc),'code %x %08x'%(FX,word(FX)))}
on=hold.cmd(f,0x800); off_=hold.cmd(f,0); install(f,z); X=[]; P={v:[] for v in VAR}
def approach(side,var):
    S,Q,d=place(f,z,side); S=S.replace(' 128 2 ',' 128 -12 ') if var=='miss' else S; a,b=SW[var]
    t=(a+'; ' if a else '')+'w32 %x 7fff7fff; %s; %s; wait 650; w32 %x 0; '%(E+SE*z+540,S,CLIP,RING)+'; '.join('%s; wait %d; %s; wait %d'%(on,W,off_,W) for k in range(K))+('; '+b if b else '')
    send(f,t,30,1,K*2*W/1000+1); n_,R=ring(f); dt,h,s=table(R); G={'ohne':[],'Schuss':[],'Treffer':[]}
    for j in range(len(dt)):
        a1=min([j+1-x for x in s if x<=j+1] or [99]); b1=min([j+1-x for x in h if x<=j+1] or [99])
        if a1>24 and b1>24 and j+1<len(R) and not any(0<x-j-1<3 for x in s): G['ohne'].append(dt[j])
        elif min(a1,b1)<=6: G['Schuss'].append(dt[j])
        if b1<=6: G['Treffer'].append(dt[j])
    return G,d,len(s),len(h),R
try:
    for i in range(n):
        for var in random.Random(i).sample(VAR,len(VAR)):
            for side in ((1,0) if place(f,z,1)[1][0]<1100 else (0,1)):
                G,d,ns,nh,R=approach(side,var); m={k:np.mean(v) if v else float('nan') for k,v in G.items()}; X.append((var,side,R)); P[var].append((m['ohne'],m['Schuss'],nh))
                print('%d %-6s Seite %d Abstand %3.0f: ohne %.2f (%d)  im Feuer %.2f (%d)  Schuesse %d Treffer %d'%(i+1,var,side,d,m['ohne'],len(G['ohne']),m['Schuss'],len(G['Schuss']),ns,nh),flush=True)
finally:
    send(f,'; '.join(x for v in SW.values() for x in v[1:] if x)+'; '+off_,10,1); off(f); print('zurueckgestellt:',all(r32(a)==0x1000000 for a in vals) and r32(FX)==word(FX) and r32(HIT)==word(HIT)); f.quit(); json.dump(X,open('@BO3@/logs/hitwhat_%s.json'%name,'w'))
print('%-7s %8s %9s %10s  %s'%('','ohne','im Feuer','Aufschlag','gegen normal')); base=None
for v in VAR:
    p=np.array(P[v],float); e=p[:,1]-p[:,0]; e=e[~np.isnan(e)]; se=e.std(ddof=1)/len(e)**.5; base=base or (e.mean(),se)
    print('%-7s %5.2f ms %6.2f ms %+6.2f +- %.2f ms  %+.2f +- %.2f ms  Treffer je Anlauf %.1f'%(v,np.nanmean(p[:,0]),np.nanmean(p[:,1]),e.mean(),se,e.mean()-base[0],(se**2+base[1]**2)**.5,p[:,2].mean()))
