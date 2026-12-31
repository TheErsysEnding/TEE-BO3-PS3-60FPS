import sys; W=sys.argv[1]; REC=sys.argv[2] if len(sys.argv)>2 else 'frame2'; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx/pd','@BO3@/build/wf2/fx','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
import lib, difflib, fpdis; sys.path[:0]=['@BO3@/build/wf2/sim']
from simtool import fphash
I=lib.unblob('../flat/in_%s.bin'%REC); O=lib.unblob('../flat/out_%s.bin'%REC)
for j in range(0,len(I),2):
    h='%x'%fphash(I[j][0]) if not isinstance(fphash(I[j][0]),str) else fphash(I[j][0])
    if not str(h).startswith(W): continue
    a,b,c=[fpdis.dec(p,3000)[0] for p in (I[j][0],O[j][0],O[j+1][0])]; print(h,len(a),len(b),len(c))
    for l in difflib.unified_diff(b,c,lineterm='',n=0): print(l)
    print('--- whole program as drawn'); print('\n'.join(a)); break
