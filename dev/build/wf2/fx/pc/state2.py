import sys,struct,json; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
import numpy as np
for sn in sys.argv[1:]:
    S=Snap(sn); J=json.load(open('@BO3@/logs/snap/%s/snap.json'%sn)); H=[]
    for a,n,f,o in J['regions']:
        a=int(a,16)
        if n>70000000: continue
        d=np.frombuffer(S.rd(a,n&~3),'>u4')
        for FE in (0x1997400,0x1a8ac80):
            for i in np.nonzero(d==FE)[0]:
                st=a+4*int(i)-6248
                try: m=np.frombuffer(S.rd(st+6256,48),'>f4').reshape(3,4)[:,:3].astype(float)
                except Exception: continue
                if not np.isfinite(m).all() or abs(m).max()>2: continue
                if abs(m@m.T-np.eye(3)).max()<1e-3: H.append((st,FE))
    print(sn,len(H),[(hex(a),hex(b)) for a,b in H])
    for st,FE in H[:4]:
        f=lambda o,n: np.frombuffer(S.rd(st+o,4*n),'>f4').astype(float)
        print('state %x placement %x'%(st,S.u32(st+7204))); print('  world',f(0,16).round(3).tolist()); print('  view',f(6256,16).round(4).tolist()); print('  proj',f(6256+64,16).round(4).tolist()); print('  vp',f(6256+128,16).round(3).tolist()); print('  eye',f(7184,4).tolist())
