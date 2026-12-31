"""predfire.py [test|live] [weapon=name] [walk] [only=0|1]: how often does the short prediction hold in the full crowd, without and with fire?  test: loads the comparing version and lists the words that differ
live: loads the current pred.c in place of the built-in one (stays loaded)   walk: the player walks to and fro meanwhile"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from pred import *; import hold,give,crowd
f=ftp(); T_='test' in ARG; LV='live' in ARG; opt=lambda k,d:([a.split('=',1)[1] for a in ARG if a.startswith(k+'=')] or [d])[0]; WP=opt('weapon','minigun'); ON=opt('only','01')
def cnt(a,W_): return [[int(x,16) for x in m.split()] for m in re.findall(r'^%08x: (.*)$'%W_,a,re.M)]
try:
    if T_ or LV: install(f,T_)
    W_=WORK if T_ or LV else 0x2c91300; g=give.load(f,WP); pl=hold.place(f)+4
    body='repeat 5; w32 %x 80008080; wait 500; w32 %x 80ff8080; wait 500; next; w32 %x 80808080'%(pl,pl,pl) if 'walk' in ARG else 'wait 5000'
    for fire in (0,1):
        if str(fire) not in ON: continue
        if T_: clear(f)
        a=send(f,crowd.prep(9)+('scall %x; wait 900; w32 18c4868 1f4; %s; wait 800; '%(g,hold.cmd(f,0x800)) if fire else '')+'%s; r32 %x 8; mark a; '%(crowd.HOME,W_)+body+'; mark b; r32 %x 8; '%W_+hold.cmd(f,0),40,1,15)
        x,y=cnt(a,W_)[:2]; (n0,t0),(n1,t1)=[(int(m[1]),int(m[2])) for m in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; print('%-6s %d Bilder, %.2f ms; Serverstaende behalten %d, ganz gerechnet %d'%('Feuer' if fire else 'ohne',n1-n0,(t1-t0)/(n1-n0),y[5]-x[5],y[6]-x[6]))
        if T_: stat(f); log(f,16)
finally:
    if T_:
        E=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); print(ldfile.load(f,[ldfile.words(a,struct.unpack_from('>I',E,a-0x10000)[0]) for a in (CALL,COPY)]).strip()[-60:])
    f.quit()
