"""wall1.py: numbers of the soft edge at the house wall (350,150) for the big blood draws: distance of the scene, distance of the sprite, s"""
from sp3 import *
for rec,ds in (('frame3',(33,40,49,52,55,58,60)),):
    m=M(rec)
    for d in draws(m,[36]):
        t=tx.info(RG(d.G),1)
        if d.prim and t['on']: break
    base=(0xc0000000 if t['loc']==1 else 0x30000000)+t['off']; w,h=t['w'],t['h']; b=m.arr(base,t['pitch']*h,np.uint8).reshape(h,t['pitch']); f=np.frombuffer(b[:,:4*w].tobytes(),'>f4').reshape(h,w)
    print(rec,'depth copy',w,h,{k:(hex(v) if isinstance(v,int) else v) for k,v in t.items() if k in ('fmt','off','loc')})
    for y,x in ((115,350),(125,350),(150,350),(150,356),(170,350),(188,350),(200,350),(100,350),(150,400),(150,330),(300,350),(300,500)): v=float(f[y,x]); print('   pixel',x,y,'d %.6g'%v,'distance %.1f'%(3.9375/v if 0<v<=1 else 0.0015625/(v-1) if v>1 else -1))
    for d in draws(m,[36]):
        if not d.prim or d.no not in ds: continue
        I=indices(d); U=np.unique(I); p=attr(d,0,U); c=attr(d,3,U); b=attr(d,9,U); C=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float32).reshape(512,4); q=p[:,0:1]*C[372]+p[:,1:2]*C[373]+p[:,2:3]*C[374]+C[375]
        print('draw',d.no,'fp',hex(d.G.get(0x8e4,0)))
        for k in range(min(len(U),16)): print('     w %.2f'%q[k,3],'z/w %.5f'%(q[k,2]/q[k,3]),'alpha',np.round(c[k,3],3),'t1',b[k])
