"""integ0.py: facts for the run of the real drawing loop: where the two states lie, the view of the 3D picture, materials that use the cloud programs, clouds in the frame data"""
import sys,struct,json; sys.path[:0]=['@BO3@/build/wf2/fpload']; from snapmem import Snap
import numpy as np, collections
for sn in sys.argv[1:]:
    S=Snap(sn); J=json.load(open('@BO3@/logs/snap/%s/snap.json'%sn)); SS=0x195b7f0; C=collections.Counter()
    for a,n,f,o in J['regions']:
        a=int(a,16); d=np.frombuffer(S.rd(a,n&~3),'>u4'); i=np.nonzero(d[:-1]==SS)[0]
        for k in i: C[int(d[k+1])]+=1
    print(sn,'words behind the pointer to the source state',[(hex(a),n) for a,n in C.most_common(8)])
    vp=S.u32(SS+7208); print('view pointer %x'%vp,'kind',S.u32(SS+7252),'eye now',[S.f(SS+7184+4*i) if hasattr(S,'f') else struct.unpack('>f',S.rd(SS+7184+4*i,4))[0] for i in range(4)])
    f=lambda a,n: np.frombuffer(S.rd(a,4*n),'>f4').astype(float).round(4)
    if vp: print(f(vp,16).reshape(4,4).tolist(),'\nviewproj',f(vp+128,16).reshape(4,4).tolist(),'\nrest',f(vp+256,16).tolist())
    # materials whose technique has a pass with the cloud programs
    want={0x01000000|0:0}; E=set()
    for e in range(0x13afa40-0x20000,0x13afa40+0x20000,4): pass
    M=0x137da40; T=collections.defaultdict(list)
    for i in range(4117):
        mat=M+0x28*i; ts=S.u32(mat+24)
        if not ts: continue
        for t in range(37):
            te=S.u32(ts+12+4*t)
            if not te: continue
            for w in range(8,48,4):
                v=S.u32(te+w)
                if 0x13b0000<=v<0x13c8000 and S.u32(v+8) in (0x0d39730,0x23d6120,0x301cab0,0x34bc440): T[mat].append((t,w,hex(v)))
    print(len(T),'materials with cloud programs',[(hex(a),v[:6]) for a,v in list(T.items())[:8]])
    for FE in (0x1997400,0x1a8ac80):
        for i in range(16):
            c=FE+0x86210+64*i; n=S.u32(c+56)>>16
            if n: print('   cloud',hex(FE),i,'count',n,'first',S.u32(c+56)&0xffff,'flag',S.rd(c+60,4).hex(),'origin',f(c+16,3).tolist(),'scale',f(c+28,1).tolist(),'radius',f(c+48,2).tolist())
