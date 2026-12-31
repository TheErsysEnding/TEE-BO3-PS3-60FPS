"""nomov.py: list 2 without movable models (as in rooms without such things): only the figures in the order of the game; for the strict simulator"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
R='@BO3@/build/wf2/sim/near/v4/run/'; B='@BO3_WSL@/build/wf2/attack_models_b/lit2/run/'
for name,plain in (('r20','r20c33'),('fire','fire33')):
    sc=Scene(name,True); m=sc.m; a=sc.cmd(2)[3]; ka,n=m.u(a),m.u(a+4); X=m.arr(ka,2*n).reshape(-1,2).astype(np.int64); Y=X[(X[:,0]>>20&15)==7]
    open(R+'%s_f.keys'%name,'wb').write(Y.astype('>u4').tobytes()); open(R+'%s_f.rec'%name,'wb').write(struct.pack('>2I',ka,len(Y)))
    t=''
    for l in open('@BO3@/build/wf2/attack_models_b/lit2/run/%s.txt'%plain):
        f=l.split(); t+=('%s'%f[0] if f[0].startswith('/') or f[0]=='-' else B+f[0])+' '+' '.join(f[1:])+'\n'
    open(R+'%s_f.txt'%name,'w',newline='\n').write('%s %x %x 0\n%s %x 8 0\n'%(W(R)+'%s_f.keys'%name,ka,8*len(Y),W(R)+'%s_f.rec'%name,a)+t); print(name,'figures only:',len(Y),'of',n,'things')
    for o in (sys.argv[1:] or ('','prev=13','prev=2')):
        r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 250 ./../spe_n %s_f.txt lit 2 0 %slit_o.img %slit_n3456.img %slit.bin@d98000 6 sw=0x3d vb=1 print=3 %s 2>&1'%(W(R),name,B,B,B,o)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
        print('===',name,o,'result',r.returncode); print('\n'.join(l[:300] for l in r.stdout.split('\n') if l.strip() and 'outside of own' not in l and 'pieces ' not in l))
