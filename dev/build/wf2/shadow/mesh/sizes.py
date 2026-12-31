"""sizes.py new.bin START UNIT: reads the tables out of a kept result (they lie behind the transfers) and shows how the memory of the finished things is spread: number of things, triangles, corners, bytes, gain by the bench model"""
import sys,struct,numpy as np; f,ST,U=sys.argv[1],int(sys.argv[2],16),48; d=open(f,'rb').read(); n=8+ST; A=d[-2*n:-n]; B=d[-n:]; a,b=struct.unpack('>I',A[:4])[0],struct.unpack('>I',B[:4])[0]; assert struct.unpack('>I',A[4:8])[0]==ST; A,B=A[8:],B[8:]; OFF=0x13080; RA=(ST-OFF)//U; RB=(ST-0x80)//U
tail=int(sys.argv[3],16) if len(sys.argv)>3 else 0; rows=[]; other=[0,0]
for sel,(o,sets) in enumerate(((0x80,512),(0x8080,256),(0xc080,256))):
    for e in struct.iter_unpack('>4I',A[o:o+sets*64]):
        t=e[3]&0xffff; p=e[2]
        if not e[0] and not e[1]: continue
        if t==0xffff or not t: continue
        if not t&0x8000: other[0]+=1; other[1]+=6*t; continue
        t&=0x7fff; i=p&0xffff; P=A[OFF+U*i:] if False else (A,OFF+U*i) if i<RA else (B,0x80+U*(i-RA)); I=np.frombuffer(P[0],'>u2',3*t,P[1]); nv=len(np.unique(I)); assert int(I.max())-int(I.min())+1==nv,(t,nv); rows.append((sel,t,nv,((6*t+U-1)//U+(12*nv+U-1)//U)*U))
R=np.array(rows); print('entries in the world form %d (far %d, near %d), other lists %d with %d KB'%(len(R),(R[:,0]==0).sum(),(R[:,0]==1).sum(),other[0],other[1]>>10)); D=.082/893; VK=.074/R[R[:,0]==0][:,2].sum()
for lim in (16,32,48,64,96,128,160,200,256,320,400,512,700,1024):
    s=R[R[:,1]<=lim]; r=R[R[:,1]>lim]; print('t <= %4d: %4d things, %6d triangles, %6d corners, %5d KB; the larger ones as short lists %4d KB; together %4d KB; gain by the model %.3f ms'%(lim,len(s),s[:,1].sum(),s[:,2].sum(),s[:,3].sum()>>10,6*r[:,1].sum()>>10,(s[:,3].sum()+6*r[:,1].sum())>>10,len(s)*D+s[:,2].sum()*VK))
