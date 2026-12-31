"""state.py snap: where the source state of the renderer lies in a memory picture (word +6248 = frame data, +7204 = placement), and the matrices in it"""
import sys,struct; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
import numpy as np
for sn in sys.argv[1:]:
    S=Snap(sn); print(sn,[a for a in dir(S) if not a.startswith('_')][:20]); hits=[]
    J=S.R if hasattr(S,'R') else None
    import json; J=json.load(open('@BO3@/logs/snap/%s/snap.json'%sn))
    for a,n,f,o in J['regions']:
        a=int(a,16)
        if n>70000000: continue
        d=np.frombuffer(S.rd(a,n&~3),'>u4') if n<70000000 else None
        if d is None: print('skip %x %x'%(a,n)); continue
        for FE in (0x1997400,0x1a8ac80):
            k=np.nonzero(d==FE)[0]
            for i in k:
                j=i+(7204-6248)//4
                if j<len(d) and (d[j]==0x19595c0 or 0x1900000<d[j]<0x1c00000): hits.append((a+4*int(i)-6248,FE,int(d[j])))
    print(sn,len(hits),[tuple(hex(x) for x in h) for h in hits[:12]])
    for st,FE,pl in hits[:4]:
        f=lambda o,n: np.frombuffer(S.rd(st+o,4*n),'>f4')
        print('state %x'%st); print('  world',f(0,16).round(3).tolist()); print('  view 6256',f(6256,16).round(4).tolist()); print('  proj',f(6256+64,16).round(4).tolist()); print('  vp',f(6256+128,16).round(3).tolist()); print('  eye',f(7184,4).tolist(),'inv?',f(6256+192,16).round(3).tolist())
