"""timeline.py [seconds] [ms between two shots, 0 = keep firing] [name]: exact time of every picture (recorder tl.S on the main thread) with the single zombie, limit lifted:
mean time of a picture by its distance from the last hit"""
import sys; sys.path.insert(0,'@BO3@/src'); B=sys.argv[1:]; sys.argv=['x']
from onehit import *; import numpy as np, cload, ldfile
RING,AT,SITE=ldfile.AREA.get('tl',(0,0))[0],ldfile.CODE['tl'][0],0x16e030; PRE=0xdc3700      # RING 0: the installed version uses this place itself, only install() and ring() need it
def install(f,ent):
    assert RING, 'no place for the recorder in this version'
    b,s=cload.build(['@BO3@/src/patch/tl.S'],AT,(),'tl') if 0 else build(); ldfile.load(f,[(RING,struct.pack('>III',0,E+SE*ent+540,0x18c42e8+0x20)+bytes(20)),(AT,b)]); send(f,'code %x %08x'%(SITE,0x48000001|(AT-SITE)&0x3fffffc),10,1)
def build():
    import subprocess
    p='@BO3@/build/pred/tl.S'; t=open('@BO3@/src/patch/tl.S',encoding='utf8').read().replace('RING@ha','%#x@ha'%RING).replace('RING@l','%#x@l'%RING); open(p,'w',newline='\n').write(t); return cload.build([p],AT,(),'tl')
def off(f): send(f,'code %x %08x'%(SITE,0x48000001|(0x418dec-SITE)&0x3fffffc),10,1)
def ring(f):
    send(f,'dump %x 4020'%RING,20,1.5); time.sleep(.8); d=get(f,T+'tee_dump.bin'); n=struct.unpack('>I',d[:4])[0]; R=[struct.unpack('>8I',d[32+32*(i%512):64+32*(i%512)]) for i in range(max(0,n-511),n)]; return n,R
def table(R):
    t=[r[0] for r in R]; dt=[((b-a)&0xffffffff)/79800. for a,b in zip(t,t[1:])]; hp=[r[2]>>16 for r in R]; am=[r[1]&0xffff for r in R]
    hit=[i for i in range(1,len(R)) if hp[i]<hp[i-1]]; shot=[i for i in range(1,len(R)) if am[i]!=am[i-1]]; return dt,hit,shot
if __name__=='__main__':
    sec=float(B[0]) if B else 6; gap=int(B[1]) if len(B)>1 else 0; f=ftp(); z=[one(f)]; print('Zombie',z)
    try:
        install(f,z[0]); base=[]; D={}; S,dist=spot(f,z[0]); print(S,'Abstand %.0f'%dist)
        send(f,'%s; %s; wait %d'%(S,CLIP,sec*1000),sec+15,1,sec); n,R=ring(f); dt,h,s=table(R); print('ohne Feuer: %d Bilder, Mittel %.2f ms, Median %.2f, laengstes %.1f'%(len(dt),np.mean(dt),np.median(dt),max(dt)))
        send(f,'w32 %x 7fff7fff'%(E+SE*z[0]+540),10,1); k=hold.cmd(f,0x800); o=hold.cmd(f,0)
        send(f,'%s; %s; '%(S,CLIP)+(k+'; wait %d; '%(sec*1000)+o if not gap else 'repeat %d; %s; wait 60; %s; wait %d; next'%(sec*1000/(gap+60),k,o,gap)),sec+15,1,sec); n,R=ring(f); dt,h,s=table(R)
        print('mit Feuer:  %d Bilder, Mittel %.2f ms, Median %.2f, laengstes %.1f, Schuesse %d, Bilder mit Treffer %d'%(len(dt),np.mean(dt),np.median(dt),max(dt),len(s),len(h)))
        for i in range(len(dt)):
            q=[i+1-x for x in h if x<=i+1]; d=min(q) if q else 99; D.setdefault(min(d,12),[]).append(dt[i])
        print('Abstand vom Bild, in dem die Gesundheit sank -> Zeit:',' '.join('%d:%.1f(%d)'%(d,np.mean(D[d]),len(D[d])) for d in sorted(D)))
        print('Folge (* Treffer):',' '.join('%.0f%s'%(dt[i],'*' if i+1 in h else '') for i in range(min(len(dt),120))))
        if len(B)>2: open('@BO3@/logs/hit_%s.json'%B[2],'w').write(json.dumps(R))
    finally: off(f); f.quit()
