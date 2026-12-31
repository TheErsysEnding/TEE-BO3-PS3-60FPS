import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *
np.set_printoptions(precision=3,suppress=True,linewidth=170)
sc=Scene('r20'); m=sc.m; F=sc.F; DATA=0x2740000
print('figures: surfaces, bones, first offset, length'); print([(len(f),max(e[3]+e[4] for e in f),hex(f[0][1]),hex(max(e[1]+48*e[3] for e in f)-f[0][1])) for f in F][:20]); f=F[int(sys.argv[1])]; print('entries',[(hex(e[0]),hex(e[1]),hex(e[2]),e[3],e[4]) for e in f])
def mats(off,n): a=m.arr(sc.pool+ROOM+(off>>7)*144,((n*48+127)//128)*36).astype('>u4'); return a
a=mats(f[0][1],2); print('bone commands',['%08x'%int(x) for x in a[:40]])
nb=max(e[3]+e[4] for e in f); rows=np.zeros((nb,8),'>f4'); rows[:,3]=1; rows[:,4:7]=np.array([900,-5200,150]); rows[:,7]=2
mask=[0]*6
for b in range(nb): mask[b>>5]|=0x80000000>>(b&31)
q=Script(); q.seed(1,0); q.img('skin0'); q.M(DATA,rows.tobytes()); q.fill(sc.pool+ROOM+(f[0][1]>>7)*144,0x2000,0x11111111); q.A(0); sc.bone(q,'skin0',command(sc.fd+f[0][0],len(f),36*len(f),nb,DATA,sc.org,mask)); q.run(0); q.D(VR+f[0][1],48*200); q.D(sc.pool+ROOM+(f[0][1]>>7)*144,0x2000); q.info(); O,t,rc=go(q,sc.regs,'bd'); print(t[:300]); M=np.frombuffer(O[0],'>f4').reshape(-1,3,4); print('instructions',O[2][0][0]); e=f[0]; print(M[:3]); print(M[e[3]-2:e[3]+2]); c=np.frombuffer(O[1],'>u4'); print('commands',['%08x'%int(x) for x in c[:40]])
