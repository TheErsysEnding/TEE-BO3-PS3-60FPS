import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *; import skel
np.set_printoptions(precision=3,suppress=True,linewidth=170)
sc=Scene('r20'); m=sc.m; ident=[]
for f in sc.F: nb,_=skel.bones(f); r=np.zeros((nb,8)); r[:,3]=1; r[:,4:7]=sc.org; r[:,7]=2; ident.append(r)
out=skel.runall_(sc,ident); f=sc.F[5]; e=f[0]; k=((48*e[3]+127)//128)
print('raw identity',['%08x'%int(x) for x in np.frombuffer(out[(e[1]>>7)*144:(e[1]>>7)*144+160],'>u4')]); print('raw recorded',['%08x'%int(x) for x in m.arr(sc.pool+ROOM+(e[1]>>7)*144,40)])
a=np.frombuffer(skel.piecesof(out[(e[1]>>7)*144:],0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,3,4).astype(float); g=np.frombuffer(skel.piecesof(m.arr(sc.pool+ROOM+(e[1]>>7)*144,k*36).tobytes(),0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,3,4).astype(float)
for b in (0,1,5): print(b,'identity\n',a[b],'\nrecorded\n',g[b]); Bi=np.vstack([a[b],[0,0,0,1]]); G=np.vstack([g[b],[0,0,0,1]]); D=G@np.linalg.inv(Bi); print('D\n',D,'\n q',skel.quat(D[:3,:3]))
