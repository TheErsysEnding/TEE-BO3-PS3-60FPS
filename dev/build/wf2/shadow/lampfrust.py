"""lampfrust.py rec: do the volumes of the lamps with a shadow map touch the camera's view volume at all?  (8 corners of the lamp's volume against the 6 planes of the camera and the other way round)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1]; m=M(rec); L=[]; cam=None; last=None
for o in draws(m,(8,9,12)):
    if isinstance(o,tuple): continue
    if o.step==12:
        if o.prim and cam is None and not skinned(o): cam=(vpm(o).astype(np.float64),np.frombuffer(o.C[0x19b:0x19c].astype('>u4').tobytes(),'>f4').copy(),o)
        continue
    if not o.prim: last=[o.step,None,None]; L.append(last); continue
    if last[1] is None and not skinned(o): last[1]=vpm(o).astype(np.float64); last[2]=np.frombuffer(o.C[0x19b:0x19c].astype('>u4').tobytes(),'>f4').copy()
print('camera position constant c411',cam[1]); print('camera matrix (rows c372..375)\n',np.round(cam[0],5))
def corners(v,zn=1.,zf=1e-3):
    """world corners of the clip volume; z/w = 1 near, about 0 far (reversed depth)"""
    A=np.linalg.inv(v); O=[]
    for x in(-1,1):
        for y in(-1,1):
            for z in(zn,zf): p=np.array([x,y,z,1.])@A; O.append(p[:3]/p[3])
    return np.array(O)
def planes(v): c=[v[:,i] for i in range(4)]; return np.array([c[3]+c[0],c[3]-c[0],c[3]+c[1],c[3]-c[1],c[3]-c[2],c[2]])
for k,(s,v,e) in enumerate(L):
    if v is None: print(k,'empty'); continue
    # positions of the depth steps are relative to an origin: c379 carries (origin - eye); world surfaces use identity matrices, so both are in the same space
    C=corners(v,1.,0. if s==8 else 1e-3); P=planes(cam[0]); d=C@P[:,:3].T+P[:,3]; o1=(d<0).all(0)
    Cc=corners(cam[0],1.,1e-5); Pl=planes(v); d2=Cc@Pl[:,:3].T+Pl[:,3]; o2=(d2<0).all(0)
    print('map %d step %d light at %s  corners %s..%s | all corners outside of camera plane %s | camera volume outside of plane %s'%(k,s,e[:3] if e is not None else None,np.round(C.min(0)),np.round(C.max(0)),np.flatnonzero(o1).tolist(),np.flatnonzero(o2).tolist()))
    print('    matrix',np.round(v,4).tolist())
