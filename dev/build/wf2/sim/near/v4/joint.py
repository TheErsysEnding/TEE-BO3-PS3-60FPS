"""joint.py [runs]: r_draw_lit with order's figure lists (attack_order4, lit5) against the same program with the driver of the models' own lists in it (litall), strict simulator of attack_models_b (only read), list 2 in the order of the part near:
every draw must come, with the same state, and the triangles must be the visible ones of the same surface"""
import sys; A=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
O4='@BO3_WSL@/build/wf2/attack_order4/'; R='@BO3@/build/wf2/sim/near/v4/run/'; N=A[0] if A else '6'
for name in ('r20','fire'):
    sc=Scene(name,True); m=sc.m; a=sc.cmd(2)[3]; ka,n=m.u(a),m.u(a+4)
    for mode in (0,1,2):
        X=m.arr(ka,2*n) if not mode else np.array(json.load(open('@BO3@/build/wf2/sim/near/keys_%s_%d.json'%(name,mode))),np.int64).reshape(-1); assert len(X)==2*n
        open(R+'%s_%d.keys'%(name,mode),'wb').write(X.astype('>u4').tobytes()); t=open(R+'%sv5_0.txt'%name).read(); open(R+'%s_%d.txt'%(name,mode),'w',newline='\n').write('%s %x %x 0\n'%(W(R)+'%s_%d.keys'%(name,mode),ka,8*n)+t)
        for lst,opt_ in (('2,13',''),('2','prev=13')):
            r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 250 @BO3_WSL@/build/wf2/attack_models_b/lit2/spe %s_%d.txt lit %s 0 %sbin/lit5.bin %sbin/litall.bin %sbin/ilists_d3ec80.bin@d3ec80 %s sw=0x3d vb=1 print=3 %s 2>&1'%(W(R),name,mode,lst,O4,O4,O4,N,opt_)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
            print('===',name,'near',mode,'list',lst,opt_,'result',r.returncode); print('\n'.join(l[:420] for l in r.stdout.split('\n') if l.strip()))
