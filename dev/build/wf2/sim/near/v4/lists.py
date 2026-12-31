"""lists.py: which lists of the two snapshots are drawn by r_draw_lit (things and kinds in them), and every one of them behind list 2 or 13 on the same processor (program not loaded again), models' program against the game's"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
R='@BO3@/build/wf2/sim/near/v4/run/'; B='@BO3_WSL@/build/wf2/attack_models_b/lit2/run/'
fix=sys.argv[1] if len(sys.argv)>1 else '0'
for name,plain in (('r20','r20c33'),('fire','fire33')):
    sc=Scene(name,True); m=sc.m; K=[]
    t=''
    for l in open('@BO3@/build/wf2/attack_models_b/lit2/run/%s.txt'%plain):
        f=l.split(); t+=('%s'%f[0] if f[0].startswith('/') or f[0]=='-' else B+f[0])+' '+' '.join(f[1:])+'\n'
    open(R+'%s_p.txt'%name,'w',newline='\n').write(t)
    for st in range(39):
        a=sc.cmd(st)[3]; ka,n=m.u(a),m.u(a+4)
        if not 0<n<5000 or not 0x10000<ka<0x30000000: continue
        X=m.arr(ka,2*n).reshape(-1,2).astype(np.int64); c=collections.Counter(int(h)>>20&15 for h in X[:,0]); K.append((st,n,dict(c),int(X[0,0])>>20&15))
    print(name,'list, things, kinds, first:',K)
    for prev in (2,13):
        for st,n,c,f0 in K:
            if st in (1,29): continue
            r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 60 ./../spe_n %s_p.txt lit %d 0 %slit_o.img %slit_n3456.img %slit.bin@d98000 2 sw=0x3d vb=0 print=0 prev=%d fixn=%s 2>&1'%(W(R),name,st,B,B,B,prev,fix)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
            o=r.stdout; q=[l for l in o.split('\n') if 'other command' in l or 'stopped' in l]; dr=re.search(r'draws (\d+) \(unch',o) if 0 else None; import re as _r; w=_r.search(r'with filter .*?draws (\d+)',o); g=_r.findall(r'draws (\d+); not whole',o)
            print('  list %2d (first kind %d, %4d things) behind list %2d: %s'%(st,f0,n,prev,'WRONG, other commands' if any('other command' in l for l in q) else 'stopped' if q else 'right'),'draws',g[:1],'->',w[1] if w else '?','result',r.returncode)
