"""grid.py record : real gain of meshes: cells of a G x G grid per picture of a sprite are kept when a texel in the cell (with a margin) has alpha > level; pixels from px3.pix / px2.pix.  Prints area left per grid size, cells, textures"""
import sys, struct, numpy as np, collections; sys.path[:0]=['@BO3@/build/wf2/mem','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from frame import Mem
r=sys.argv[1]; LEV=int(sys.argv[2]); MAR=float(sys.argv[3]); RGBA=(); px={'frame3':'alpha/px3','frame2':'alpha/px2'}[r]; m=Mem(r); z=np.load(r+'.npz',allow_pickle=True); R=np.load(r+'_reg.npy',mmap_mode='r'); idx=np.nonzero(z['step']==36)[0]
half=lambda h: float(np.frombuffer(struct.pack('<H',h),'<f2')[0])
def alpha(off,loc,fmt,w,h):
    """alpha of mip 0, 0..255"""
    base=0xc0000000+off if loc==1 else 0x30000000+off
    if fmt==0x86:
        b=m.b(base,w*h//2)
        if b is None: return None
        q=np.frombuffer(b,'u1').reshape(-1,8); c0=q[:,0].astype(int)|q[:,1].astype(int)<<8; c1=q[:,2].astype(int)|q[:,3].astype(int)<<8; bits=np.unpackbits(q[:,4:8],axis=1,bitorder='little').reshape(-1,16,2); i=bits[:,:,0]+2*bits[:,:,1]; a=np.where((c0<=c1)[:,None]&(i==3),0,255)
    elif fmt in(0x87,0x88):
        b=m.b(base,w*h)
        if b is None: return None
        q=np.frombuffer(b,'u1').reshape(-1,16)
        if fmt==0x87: n=q[:,:8]; a=np.stack([n&15,n>>4],-1).reshape(-1,16)*17
        else:
            a0=q[:,0].astype(int); a1=q[:,1].astype(int); bits=np.unpackbits(q[:,2:8],axis=1,bitorder='little').reshape(-1,16,3); i=bits[:,:,0]+2*bits[:,:,1]+4*bits[:,:,2]; T=np.zeros((len(q),8)); T[:,0]=a0; T[:,1]=a1; g=a0>a1
            for k in range(2,8): T[:,k]=np.where(g,((8-k)*a0+(k-1)*a1)/7,((6-k)*a0+(k-1)*a1)/5 if k<6 else 0 if k==6 else 255)
            a=np.take_along_axis(T,i,1)
    else: return None
    bw,bh=w//4,h//4; return a.reshape(bh,bw,4,4).transpose(0,2,1,3).reshape(h,w)
TEX={}
def tex(row):
    g=lambda x:int(R[row][x>>2]); o,f,s=g(0x1a00),g(0x1a04),g(0x1a18); k=(o,f>>8&0xff,s)
    if k not in TEX: TEX[k]=alpha(o,f&3,f>>8&0x9f if (f>>8&0xff)<0x80+0x20 else f>>8&0x9f,s>>16,s&0xffff)
    return k,TEX[k]
T=np.fromfile(px+'.tri','<f4').reshape(-1,40); H=T[:,:4].copy().view('<u4'); P=np.memmap(px+'.pix','<u8',mode='r'); tri=(P>>np.uint64(37)).astype(np.int64); al=(P>>np.uint64(8)&np.uint64(255)).astype(np.int32); X=(P>>np.uint64(27)&np.uint64(1023)).astype(np.float64)+.5; Y=(P>>np.uint64(17)&np.uint64(1023)).astype(np.float64)+.5
o=np.argsort(tri,kind='stable'); st=np.searchsorted(tri[o],np.arange(len(T)+1)); GR=(8,16,32,64); out=[]; info=collections.OrderedDict(); bad=0
def occ(key,A,cols,rows,G,lev,mar):
    k=(key,cols,rows,G,lev,mar)
    if k in info: return info[k]
    h,w=A.shape; fw,fh=w//cols,h//rows; O=np.zeros((rows,cols,G,G),bool); B=A>lev; S=np.zeros((h+1,w+1),np.int64); S[1:,1:]=B.cumsum(0).cumsum(1)
    for i in range(rows):
        for j in range(cols):
            x0=j*fw+np.arange(G)*fw/G-mar; x1=j*fw+(np.arange(G)+1)*fw/G+mar; y0=i*fh+np.arange(G)*fh/G-mar; y1=i*fh+(np.arange(G)+1)*fh/G+mar; cl=lambda v,n:np.clip(v,0,n).astype(int); xa,xb,ya,yb=cl(np.floor(x0),w),cl(np.ceil(x1),w),cl(np.floor(y0),h),cl(np.ceil(y1),h); O[i,j]=(S[np.ix_(yb,xb)]-S[np.ix_(ya,xb)]-S[np.ix_(yb,xa)]+S[np.ix_(ya,xa)])>0
    info[k]=O; return O
for t in range(0,len(T)-1,1):
    if H[t,3]%2 or H[t,1]!=H[t+1,1]: continue
    d=int(H[t,1]); row=idx[d]; g=lambda x:int(R[row][x>>2]); a=o[st[t]:st[t+1]]; b=o[st[t+1]:st[t+2]]; n=len(a)+len(b)
    if n<2000 or g(0x1740)!=0x12842: continue
    key,A=tex(row)
    if A is None: bad+=n; continue
    ia=(0x30000000 if g(0x1820)&1 else 0xc0000000)+g(0x181c); ix=struct.unpack('>6H',m.b(ia+2*(int(z['first'][row])+3*int(H[t,3])),12)); o0=g(0x1680); vb=(0x30000000 if o0>>31 else 0xc0000000)+(o0&0x7fffffff)
    V=[m.b(vb+40*k,40) for k in (ix[0],ix[1],ix[2],ix[4])]; po=[struct.unpack('>3f',v[:12]) for v in V]; uv=[[half(q) for q in struct.unpack('>4H',v[20:28])] for v in V]; ca=[v[16:20].hex() for v in V]
    para=max(abs(po[0][k]+po[2][k]-po[1][k]-po[3][k]) for k in range(3)); us=[q[0] for q in uv]; vs=[q[1] for q in uv]; w_=max(us)-min(us); h_=max(vs)-min(vs); two=uv[0][0]!=uv[0][2] or uv[0][1]!=uv[0][3]
    U=[];W=[]
    for k,s in ((t,a),(t+1,b)):
        if not len(s): continue
        q=T[k].astype(np.float64); xx=q[[4,16,28]]; yy=q[[5,17,29]]; rr=q[[6,18,30]]; M=np.linalg.pinv(np.array([xx,yy,[1,1,1]]).T); r1=M@rr; D=r1[0]*X[s]+r1[1]*Y[s]+r1[2]; e=[]
        for c in range(4): pu=M@(q[[8+c,20+c,32+c]]*rr); e.append((pu[0]*X[s]+pu[1]*Y[s]+pu[2])/D)
        U.append(np.array(e)); W.append(s)
    U=np.concatenate(U,1); s=np.concatenate(W); out.append((d,n,key,A,w_,h_,two,para,U,al[s]>0,ca))
print('pixels of sprites whose texture could not be read:',bad)
# grid of the pictures: largest width of a sprite per texture
C={}
for d,n,key,A,w_,h_,two,para,U,c,ca in out: q=C.setdefault(key,[0,0]); q[0]=max(q[0],w_); q[1]=max(q[1],h_)
S=collections.defaultdict(lambda:collections.defaultdict(float)); lost=collections.Counter()
for d,n,key,A,w_,h_,two,para,U,c,ca in out:
    cols=max(1,round(1/C[key][0])); rows=max(1,round(1/C[key][1])); s=S[key]; s['n']+=n; s['sprites']+=1; s['useful']+=c.sum(); s['two']+=two*n; s['para']=max(s['para'],para); s['grid']=(cols,rows)
    for G in GR:
        a_=int(ca[0][6:8],16)/255 if d not in RGBA else 1.
        s['ca']=max(s['ca'],a_); mag=np.sqrt(n/max(w_*h_*(key[2]>>16)*(key[2]&0xffff),1)); s['mag']+=mag*n
        for lev in ((.499/a_ if a_>0 else 255) if LEV==1 else [l for l in (0,2,7,20) if l<=.499/max(a_,1/255)][-1] if LEV==2 else 0,):
            O=occ(key,A,cols,rows,G,lev,MAR if mag>1 else 1/mag+1); keep=np.zeros(U.shape[1],bool)
            for q in ((0,1),(2,3)) if two else ((0,1),):
                u=np.clip(U[q[0]],0,.999999)*cols; v=np.clip(U[q[1]],0,.999999)*rows; i=u.astype(int); j=v.astype(int); keep|=O[j,i,((v-j)*G).astype(int),((u-i)*G).astype(int)]; s['c%d'%G]+=np.count_nonzero(O[int(np.median(j)),int(np.median(i))])
            s['k%d'%G]+=keep.sum(); lost[G]+=(c&~keep).sum()
print('useful pixels lost:',dict(lost)); tot=collections.Counter()
for key,s in sorted(S.items(),key=lambda q:-q[1]['n']):
    print('%8x fmt %02x %4dx%-4d grid %s sprites %3d pixels %8d useful %.3f two pictures %.2f corner error %.4f | '%(key[0],key[1],key[2]>>16,key[2]&0xffff,s['grid'],s['sprites'],s['n'],s['useful']/s['n'],s['two']/s['n'],s['para'])+'alpha %.2f mag %.1f  '%(s['ca'],s['mag']/s['n'])+'  '.join('%d: %.3f (%d)'%(G,s['k%d'%G]/s['n'],s['c%d'%G]/s['sprites']) for G in GR)); 
    for k in ['n','useful']+['k%d'%G for G in GR]: tot[k]+=s[k]
print('all: pixels %d useful %.3f | '%(tot['n'],tot['useful']/tot['n'])+'  '.join('%d: %.3f'%(G,tot['k%d'%G]/tot['n']) for G in GR))
