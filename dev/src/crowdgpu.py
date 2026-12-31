"""crowdgpu.py [rounds] [variants]: graphics chip in the fixed crowd: time per picture and per drawing step without and with fire of the Death Machine (1 s each, position of the chip every 200 us)
variants: none = no fire, fire = constant fire, nofx = fire without new effects; a + behind the name = with the shorter pixel programs of fpospe.py (needs fpospe.py load; only for builds in which 2c96404 is free: in zm19s it is the return address of a measured call, writing there stopped the console on 2026-12-30 19:33)"""
import sys,re,struct,time,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from remote import send; from ps3 import *; import hold,give,crowd,rsxs
EF=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',EF,a-0x10000)[0]; FX,RET0=0x28b3d0,0x14d3c; OFF='code %x %08x; '%(FX,0x48000000|(RET0-FX)&0x3fffffc); ON='code %x %08x'%(FX,word(FX))
N=int(A[0]) if A else 2; MO=A[1].split(',') if len(A)>1 else ['none','fire']; NM=lambda k:'keine' if not k else rsxs.NAMES[k-1>>1] if k-1>>1<len(rsxs.NAMES) else str(k)
f=ftp(); g=give.load(f,'minigun'); R={}; ST={}
try:
    for i in range(N):
        for m in (MO if i%2==0 else MO[::-1]):
            a=send(f,crowd.prep(9)+'scall %x; wait 900; %s; '%(g,crowd.HOME)+(OFF if m[:4]=='nofx' else '')+('w32 2c96404 1; ' if m[-1]=='+' else '')+'gpu 1; '+('' if m[:4]=='none' else hold.cmd(f,0x800)+'; ')+'wait 700; mark a; rsx 5000 200; mark b; '+hold.cmd(f,0)+'; gpu 0; '+ON+'; where',45,1,13)
            (n0,t0),(n1,t1)=[(int(v[1]),int(v[2])) for v in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; time.sleep(.6); open(rsxs.L+'cg.rsx','wb').write(get(f,T+'tee_dump.bin')); S=rsxs.load('cg'); ft=(t1-t0)/(n1-n0); W=S[-1][0]-S[0][0]; K=collections.Counter(); q=ST.setdefault(m,[collections.Counter(),0.]); q[1]+=W/ft
            for u,v in zip(S,S[1:]):
                k=rsxs.kind(u[1],u[2],u[4]); K[k]+=v[0]-u[0]
                if k!='leer': q[0][NM(u[3])]+=v[0]-u[0]
            R.setdefault(m,[]).append((ft,)+tuple(K[k]/W*ft for k in ('arbeitet','SPE','leer'))); print('%-5s Bild %.1f ms, Chip arbeitet %.1f, wartet auf SPE %.1f, leer %.1f'%((m,)+R[m][-1]),flush=True)
finally: send(f,hold.cmd(f,0)+'; gpu 0; '+('w32 2c96404 0; ' if any(m[-1]=='+' for m in MO) else '')+ON,10,1); f.quit()
for m in MO: L=R[m]; print('Mittel %-5s Bild %.2f ms, arbeitet %.2f, SPE %.2f, leer %.2f'%((m,)+tuple(sum(x)/len(L) for x in zip(*L))))
T={m:{k:v/ST[m][1] for k,v in ST[m][0].items()} for m in MO}; print('ms je Bild und Schritt   '+' '.join('%7s'%m for m in MO))
for k in sorted(set().union(*T.values()),key=lambda k:-max(T[m].get(k,0) for m in MO)):
    v=[T[m].get(k,0) for m in MO]
    if max(v)>.1: print('  %-24s'%k+' '.join('%7.2f'%x for x in v))
json.dump({m:[T[m],R[m]] for m in MO},open('@BO3@/logs/crowdgpu.json','w'))
