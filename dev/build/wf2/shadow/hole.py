"""hole.py rec [margin texels of map 1]: casters of the far sun map that lie completely inside the area of the near sun map (there the picture reads the near map)"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1]; MG=float(sys.argv[2]) if len(sys.argv)>2 else 4; m=M(rec); D_='@BO3@/build/wf2/shadow/'; R=pickle.load(open(D_+rec+'_draws.pkl','rb'))
V=[]; k=-1
for o in draws(m,(8,)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; continue
    if len(V)==k: V.append(vpm(o).astype(np.float64))
# map 0 corner points in map 1: x_clip = p.v; same direction, only scale and shift differ
A0,b0=V[0][:3,:2],V[0][3,:2]; A1,b1=V[1][:3,:2],V[1][3,:2]; s=np.linalg.norm(A1[:,0])/np.linalg.norm(A0[:,0]); print('scale 0 -> 1: %.6f'%s,'same direction',np.allclose(A0*s,A1,atol=1e-9))
c=lambda v: v*s-b0*s+b1                 # clip xy of map 0 -> clip xy of map 1
lo,hi=c(np.array([-1.,-1.])),c(np.array([1.,1.])); X0,X1=lo[0]*512+512,hi[0]*512+512; Y0,Y1=-hi[1]*512+512,-lo[1]*512+512; print('area of map 0 inside map 1: x %.3f..%.3f y %.3f..%.3f'%(X0,X1,Y0,Y1))
T=lambda q:sum(r['idx'] for r in q)//3; L=[r for r in R if r['map']==1 and r.get('box') is not None]
I=[r for r in L if r['box'][0]>=X0+MG and r['box'][2]<=X1-MG and r['box'][1]>=Y0+MG and r['box'][3]<=Y1-MG]
print('map 1: %d draws %d tri; completely inside the area of map 0: %d draws %d tri; of these own texels %d draws %d tri'%(len(L),T(L),len(I),T(I),len([r for r in I if r.get('own',0)>0]),T([r for r in I if r.get('own',0)>0])))
