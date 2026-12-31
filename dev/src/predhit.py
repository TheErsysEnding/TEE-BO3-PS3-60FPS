"""predhit.py test|live|count [blocks] [weapon buttons]: the short prediction while a single zombie is hit (normal weapon): test = list of the words that differ; count = how often the built-in one holds, old = the one of version 17, loaded live"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from hitwalk import *; import pred
M=ARG[0]; n=int(ARG[1]) if len(ARG)>1 else 2; f=ftp(); z=one(f); on=hold.cmd(f,0x800); of=hold.cmd(f,0); W_=0x2c91300 if M=='count' else pred.WORK
def cnt(a): return [[int(x,16) for x in m.split()] for m in re.findall(r'^%08x: (.*)$'%W_,a,re.M)]
try:
    if M!='count': pred.install(f,M=='test',*(['@BO3@/build/pred_v17.c'] if M=='old' else []))
    for fire in (0,1):
        if M=='test': pred.clear(f)
        K=G=P_=0
        for i in range(n):
            for side in ((1,0) if place(f,z,1)[1][0]<1100 else (0,1)):
                S,Q,d=place(f,z,side); a=send(f,'w32 %x 7fff7fff; %s; %s; wait 650; '%(E+SE*z+540,S,CLIP)+(on+'; ' if fire else '')+'wait 200; r32 %x 8; mark a; wait 4000; mark b; r32 %x 8; r32 %x 1; '%(W_,W_,E+SE*z+540)+of,30,1,5); x,y=cnt(a)[:2]; h=int(re.search(r'^%08x: ([0-9a-f]{4})'%(E+SE*z+540),a,re.M)[1],16); K+=y[5]-x[5]; G+=y[6]-x[6]; P_+=0x7fff-h
        print('%-6s behalten %d, ganz gerechnet %d, Schaden %d'%('Feuer' if fire else 'ohne',K,G,P_),flush=True)
        if M=='test': pred.stat(f); pred.log(f,14)
finally:
    if M!='count':
        B_=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); print(pred.ldfile.load(f,[pred.ldfile.words(a,struct.unpack_from('>I',B_,a-0x10000)[0]) for a in (pred.CALL,pred.COPY)]).strip()[-50:])
    send(f,of,10,1); f.quit()
