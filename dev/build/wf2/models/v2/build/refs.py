import json,struct,sys,os
sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch']; sys.argv=['x']; os.chdir('@BO3@/src')
from seg import off
f=open('@BO3@/build/wf2/models/v2/build/x.elf','rb').read(); J=json.load(open('@BO3@/build/wf2/models/v2/build/x.json'))['j']; at=int(J['at'],16); P=json.load(open('@BO3@/build/wf2/models/v2/part/final3/part.json'))['parts']['ilists']['places']; W=lambda a: struct.unpack_from('>I',f,off(f,a))[0]
S=open('@BO3@/build/wf2/models/v2/part/final3/filt.S').read(); import re; R={m[0]:(m[1],int(m[2],16)) for m in re.findall(r'\.set (filt_ref_\w+), (\w+) \+ (0x[0-9a-f]+)',S)}
# places moved by mk20 (all7): the job programs may lie elsewhere now
import move; mv=getattr(move,'DELTA',0); LO=getattr(move,'LO',0); print('moved from %x by %x'%(LO,mv))
n=bad=0
for a,o,new in P:
    A=int(a,16)
    for t in ((A,) if A<LO else (A,A+mv)):
        try: w=W(t)
        except Exception: continue
        if re.match('^[0-9a-f]{8}$',new):
            if w==int(new,16): n+=1; break
        else:
            d=(w&0x3fffffc)-((w&0x2000000)<<1); y=new.split()[1]
            if w>>26==18: print(a,'%x'%t,new,'%08x -> %x'%(w,t+d),'want', ('%x'%(at+(0 if R[y][0]=='filt_prog' else 26496)+R[y][1])) if y in R else J['sym'].get(y)); n+=1; break
    else: bad+=1; print('WRONG',a,o,new,'%08x'%W(A))
print('words right',n,'wrong',bad)
