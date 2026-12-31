"""t6.py: the lists themselves: version 3, 4 and mine give the same bytes for every surface; every list = triangles of the game's list, same order, only fewer; address, type, pieces of at most 256, header; 'nothing left' in 4 / 5 = 'return' in 3"""
import sys; from h4 import *; import skel
def lists(sc,V):
    q=Script(); q.seed(1,0); q.img('skin'+V); cu=AD['cull'+V]; pool,pic=sc.pool,sc.pic; base=pool+sc.used; DN=0x80000; rows=skel.rows_of(sc); q.M(cu,open(os.environ.get('CULL'+V,H+'bin/cull%s.bin'%V),'rb').read()); [q.M(skel.DATA+skel.STEP*k,r.astype('>f4').tobytes()) for k,r in enumerate(rows)]; sc.limits(q)
    q.M(pool+HEAD,P32(pic-2,pic-2,0,0,0,0,0,0)); q.A(1); nb=0
    for k,f in enumerate(sc.F): n,mask=skel.bones(f); sc.bone(q,'skin'+V,command(sc.fd+f[0][0],len(f),36*len(f),n,skel.DATA+skel.STEP*k,sc.org,mask))
    q.run(0); q.M(pool+HEAD+0x80,sc.cam); q.M(pool+HEAD+4,P32(pic)); q.A(1); sc.bone(q,'skin'+V,command(cu,0,16,1,cu,(0,0,0),mark=MARK)); q.run(0); q.D(pool+TABLE,0x8000); q.D(base,DN); q.D(sc.fd+0xda260,16); O,t,rc=go(q,sc.regs,'t6'); assert not t.strip(),t[:300]
    T=np.frombuffer(O[0],'>u4').astype(np.int64); M4=np.frombuffer(O[1],'>u4').astype(np.int64); NONE=0x20000000|(pool+(TABLE+0x7ffc if V in('5','tall') else NONEP)-0x30000000); R={}
    for e in sc.E:
        s=e[0]>>5; w=int(T[s])
        if w==0x20000 or w==NONE: assert (V=='3')==(w==0x20000); R[s]=None; continue
        a=((w&0x1ffffffc)+0x30000000-{'3':0,'4':16,'5':8}[V]-base)//4; n=-1; assert w&15==(8 if V in('5','tall') else 0)
        if V=='4': assert list(M4[a:a+4:2])==[0,0] and M4[a+3]==5; n=int(M4[a+1]); a+=4
        if V in('5','tall'): assert M4[a+1]==0; n=int(M4[a]); a+=2
        assert [int(M4[a+i]) for i in (0,1,2,5,6)]==[0x41714,0,0x8181c,0x41808,5]; ad,ty,h=int(M4[a+3]),int(M4[a+4]),int(M4[a+7]); c=h>>18&0x7ff; assert h==0x40001824|c<<18; r=[int(x) for x in M4[a+8:a+8+c]]; assert [int(M4[a+8+c+i]) for i in range(3)]==[0x41808,0,0x20000]; f=0
        for x in r: assert x&0xffffff==f and 1<=(x>>24)+1<=256; f+=(x>>24)+1
        assert f%3==0; p=ad+0x30000000; own=ty==0x11 and base<=p<base+DN; assert p%2==0
        if V!='3': assert (n>0)==own and (not own or n*3==f)
        R[s]=(own,ty,f,O[1][p-base:p-base+2*f] if own else ad,ad)
    return R,struct.unpack('>4I',O[2])[2]-sc.used
for name in ('r20','fire'):
    for cur in (0,1):
        sc=Scene(name,cur); m=sc.m; L={v:lists(sc,v) for v in '345'}; A=L['3'][0]
        for v in '45':
            B=L[v][0]; assert set(A)==set(B); d=[s for s in A if (A[s] is None)!=(B[s] is None) or A[s] and A[s][:4]!=B[s][:4]]; assert not d,(v,d[:5],A[d[0]] and A[d[0]][:3],B[d[0]] and B[d[0]][:3])
        T0=T1=0; whole=0; none=0
        for e in sc.E:
            s=e[0]>>5; p=e[2]; x=A[s]; T0+=m.u(p+24)&0xffff
            if x is None: none+=1; continue
            b=m.u(p+48); a=m.u(p+40); a=(a-0xc0000000 if a>>30==3 else (a-0x30000000)|0x80000000) if m.u(p+20)&0x400 else a+m.u(b+64); nt=m.u(p+24)&0xffff
            if not x[0]: whole+=1; assert (x[4],x[1],x[2])==(a&0x7fffffff,0x10|a>>31,3*nt),(hex(x[4]),x[1],x[2],hex(a),nt); continue
            T1+=x[2]//3; G=m.arr((a&0x7fffffff)+0x30000000&~3,(3*nt+3)//2+1).astype('>u4').tobytes(); o=(a&3); G=np.frombuffer(G,'>u2')[o//2:o//2+3*nt].reshape(-1,3); N=np.frombuffer(x[3],'>u2').reshape(-1,3); k=0
            for tr in N:
                while k<len(G) and tuple(G[k])!=tuple(tr): k+=1
                assert k<len(G),'triangle that is not in the list of the game (or in another order)'; k+=1
        print(name,'cur' if cur else '','surfaces',len(A),'nothing left',none,'whole list of the game',whole,'own lists',len(A)-none-whole,'triangles of all surfaces',T0,'in own lists (order and corners as in the game)',T1,'- lists of version 3, 4 and mine: the same bytes; memory taken',{v:hex(L[v][1]) for v in L})
