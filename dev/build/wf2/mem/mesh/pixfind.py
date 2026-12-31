import sys, numpy as np
D=int(sys.argv[1]); PX=[tuple(int(v) for v in a.split(',')) for a in sys.argv[2:]]
T=np.fromfile('alpha/px3.tri','<f4').reshape(-1,40); H=T[:,:4].copy().view('<u4'); P=np.memmap('alpha/px3.pix','<u8',mode='r'); tri=(P>>np.uint64(37)).astype(np.int64)
rows=np.nonzero(H[:,1]==D)[0]; sel=np.isin(tri,rows); Q=np.array(P[sel]); t=tri[sel]; X=(Q>>np.uint64(27)&np.uint64(1023)).astype(int); Y=(Q>>np.uint64(17)&np.uint64(1023)).astype(int); A=(Q>>np.uint64(8)&np.uint64(255)).astype(int)
for x,y in PX:
    for i in np.nonzero((X==x)&(Y==y))[0]:
        q=T[t[i]].astype(np.float64); xx=q[[4,16,28]]; yy=q[[5,17,29]]; rr=q[[6,18,30]]; M=np.linalg.inv(np.array([xx,yy,[1,1,1]]).T); out=[]
        for ox,oy in ((x,y),(x+.5,y+.5)):
            r=M@rr; w=r[0]*ox+r[1]*oy+r[2]; out.append([round(float(((M@(q[[8+c,20+c,32+c]]*rr))@np.array([ox,oy,1]))/w),5) for c in range(4)])
        print((x,y),'triangle',int(H[t[i],3]),'sprite',int(H[t[i],3])//2,'alpha',int(A[i]),'uv',out,'corners',np.round(np.stack([xx,yy]),2).tolist())
