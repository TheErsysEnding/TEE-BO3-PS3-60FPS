"""hitprof2.py name mode[,mode..] [blocks] [ms] [us]: like hitprof.py, but the figure aims with L1 (so that nearly every shot hits) and stands only on the two places that are known to be safe;
modes: none = no fire, hit = fire at the zombie, nofx = the same without any new effect, noblood = the same without the effect at the hit place (blood, sparks, marks)
-> logs/zm6/<name>_<mode>.prf for prof.py / profdiff.py"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from timeline import *; import math, proftake as PT
C=ARG; name=C[0]; MO=C[1].split(','); N=int(C[2]) if len(C)>2 else 3; ms=int(C[3]) if len(C)>3 else 3000; us=int(C[4]) if len(C)>4 else 500
EF=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); word=lambda a: struct.unpack_from('>I',EF,a-0x10000)[0]; FX,RET0,HIT=0x28b3d0,0x14d3c,0x284b18; OFF={'nofx':'code %x %08x; '%(FX,0x48000000|(RET0-FX)&0x3fffffc),'noblood':'code %x 60000000; '%HIT}; ON='code %x %08x; code %x %08x'%(FX,word(FX),HIT,word(HIT))
f=ftp(); z=one(f); send(f,'w32 25e2190 0; w32 25dd4b0 0',10,1); h=hold.cmd(f,0xc00); l=hold.cmd(f,0x400); o=hold.cmd(f,0)
P=PT.known(f); HP=E+SE*z+540; D={m:[b'',0,0,0] for m in MO}; r=4*(4+26*len(P)); old=get(f,T+'tee_dump.bin') or b''
def place(side,m):
    a=send(f,'r32 %x 3'%(E+SE*z+432),10,1); Q=[struct.unpack('>f',bytes.fromhex(x))[0] for x in re.search(r'^[0-9a-f]{8}: ((?:[0-9a-f]{8} ?){3})',a,re.M)[1].split()]
    x,y=((857,-5331),(1400,-5335))[side]; return Q,'tp %d %d 128 2 %.0f'%(x,y,math.degrees(math.atan2(Q[1]-y,Q[0]-x)))
for i in range(N):
    for m in (MO if i%2==0 else MO[::-1]):
        for k in range(2):
            Q,S=place(0,m); side=1 if Q[0]<1130 else 0; Q,S=place(side,m)
            a=send(f,OFF.get(m,'')+'w32 %x 7fff7fff; %s; %s; wait 250; %s; wait 350; '%(HP,S,CLIP,l)+('' if m=='none' else h+'; ')+'wait 200; r32 %x 1; mark prof; prof %d %d ef0 0 f00 %s; mark ende; r32 %x 1; %s; %s; where'%(HP,ms,us,' '.join('%x'%b for n,b in P),HP,o,ON),ms/1000+30,1,ms/1000+1)
            if 'no thread' in a: sys.exit('Werkzeug lehnt ab: '+a[-300:])
            q=re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)',a,re.S); n0,t0,n1,t1=map(int,q.groups()); H=[int(v,16)>>16 for v in re.findall(r'^%08x: ([0-9a-f]{8})'%HP,a,re.M)]; time.sleep(.5); x=get(f,T+'tee_dump.bin')
            if x==old: sys.exit('keine neuen Proben')
            old=x; x=x[:len(x)//r*r]; tb=np.frombuffer(x,'>u4').reshape(-1,r//4)[:,0].astype(np.int64); st=np.diff(tb)&0xffffffff; assert np.median(st)<us*79.8*3,('Proben passen nicht',np.median(st)/79.8)
            d=D[m]; d[0]+=x; d[1]+=n1-n0; d[2]+=t1-t0; d[3]+=(H[0]-H[-1])/120 if len(H)>1 else 0; print('%d %-5s Seite %d %.2f ms = %.1f FPS, %d Proben, Schaden %d'%(i+1,m,side,(t1-t0)/(n1-n0),1000*(n1-n0)/(t1-t0),len(x)//r,H[0]-H[-1]),flush=True)
f.quit()
for m,d in D.items():
    open(PT.D+name+'_'+m+'.prf','wb').write(d[0]); json.dump(dict(fx=1,threads=[n for n,b in P],frame_ms=d[2]/d[1],words=26,build=os.environ.get('BUILD','bo3zm18m')),open(PT.D+name+'_'+m+'.prj','w')); print('%s zusammen %.2f ms, Treffer je Sekunde etwa %.1f'%(m,d[2]/d[1],1000*d[3]/d[2]))
