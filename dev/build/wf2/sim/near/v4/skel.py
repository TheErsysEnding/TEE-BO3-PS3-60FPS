"""skel.py: skeleton data (quaternion, place, weight) of every figure of a snapshot, calculated back from the finished matrices, so that complete bone jobs can run again. The pose comes out like in the recorded picture"""
from h4 import *
DATA=0x2700000; STEP=0x1800
def piecesof(buf,off0,off,n):
    """n matrices at offset off (bytes / 48 per bone) out of the bone commands (pieces of 144 bytes for 128 bytes of matrices)"""
    k=(48*n+127)//128; a=np.frombuffer(buf[:144*k],'>u4').reshape(-1,36); return a[:k,4:].astype('>u4').tobytes()
def quat(R):
    """rotation matrix -> quaternion (x, y, z, w)"""
    K=np.array([[R[0,0]-R[1,1]-R[2,2],0,0,0],[R[1,0]+R[0,1],R[1,1]-R[0,0]-R[2,2],0,0],[R[2,0]+R[0,2],R[2,1]+R[1,2],R[2,2]-R[0,0]-R[1,1],0],[R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],R[0,0]+R[1,1]+R[2,2]]])/3; w,v=np.linalg.eigh(K+np.tril(K,-1).T); return v[:,-1]
def runall_(sc,rows,prog='skin0'):
    q=Script(); q.seed(1,0); q.img(prog); n=sc.pool+ROOM; q.fill(n,144*3800,0x11111111)
    for k,f in enumerate(sc.F): q.M(DATA+STEP*k,rows[k].astype('>f4').tobytes())
    q.A(0)
    for k,f in enumerate(sc.F): nb,mask=bones(f); sc.bone(q,prog,command(sc.fd+f[0][0],len(f),36*len(f),nb,DATA+STEP*k,sc.org,mask))
    q.run(0); q.D(n,144*3800); q.info(); O,t,rc=go(q,sc.regs,'skel'); assert not t.strip(),t[:500]; return O[0]
def bones(f,rows=None):
    """number of bones, mask of the bones that are calculated (weight 0 = the game leaves this bone out)"""
    nb=max(e[3]+e[4] for e in f); mask=[0]*6
    for b in range(nb):
        if rows is None or rows[b][7]: mask[b>>5]|=0x80000000>>(b&31)
    return nb,mask
def rows_of(sc,check=True):
    p=H+'run/skel_%s_%x.pkl'%(sc.name,sc.fd)
    if os.path.exists(p): import pickle; return pickle.load(open(p,'rb'))
    ident=[]
    for f in sc.F: nb,_=bones(f); r=np.zeros((nb,8)); r[:,3]=1; r[:,4:7]=sc.org; r[:,7]=2; ident.append(r)
    out=runall_(sc,ident); m=sc.m; rows=[]
    for k,f in enumerate(sc.F):
        r=ident[k].copy()
        for e in f:
            a=np.frombuffer(piecesof(out[(e[1]>>7)*144:],0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,3,4).astype(float); g=np.frombuffer(piecesof(m.arr(sc.pool+ROOM+(e[1]>>7)*144,((48*e[3]+127)//128)*36).tobytes(),0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,3,4).astype(float)
            for b in range(e[3]):
                if not g[b].any(): continue                    # the game left this bone out: any place (all bones are calculated here, so that nothing depends on old contents of the local store)
                Bi=np.vstack([a[b],[0,0,0,1]]); G=np.vstack([g[b],[0,0,0,1]]); D=G@np.linalg.inv(Bi); R=D[:3,:3]; s=np.cbrt(abs(np.linalg.det(R))) or 1; q=quat(R/s); r[e[4]+b,:4]=q; r[e[4]+b,4:7]=D[:3,3]+sc.org; r[e[4]+b,7]=2*s
        rows.append(np.nan_to_num(r))
    if check:
        o2=runall_(sc,rows); bad=[]
        for k,f in enumerate(sc.F):
            for e in f:
                n=((48*e[3]+127)//128)*144; on=m.arr(sc.pool+ROOM+(e[1]>>7)*144,n//4); on=np.frombuffer(piecesof(on.tobytes(),0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,12).any(1).repeat(12); x=np.frombuffer(piecesof(o2[(e[1]>>7)*144:],0,0,e[3]),'>f4')[:12*e[3]]; y=np.frombuffer(piecesof(m.arr(sc.pool+ROOM+(e[1]>>7)*144,n//4).tobytes(),0,0,e[3]),'>f4')[:12*e[3]]; bad.append(float(np.abs(x-y)[on].max()) if on.any() else 0)
        print(sc.name,'figures',len(sc.F),'surfaces',len(sc.E),'biggest difference to the recorded matrices: median %.4f, 90 %%: %.4f, most %.3f'%(np.median(bad),np.percentile(bad,90),max(bad)))
    import pickle; pickle.dump(rows,open('@BO3@/build/wf2/sim/near/v4/run/'+p.split('/')[-1],'wb')); return rows
if __name__=='__main__':
    for n in ('r20','fire'):
        for c in (0,1): rows_of(Scene(n,c))
