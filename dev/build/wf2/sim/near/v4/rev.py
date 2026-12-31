"""rev.py [runs] [image folder]: a drawing job behind another one with the same program (not loaded again), whose FIRST thing is the LAST thing of the job before: every note 'block x is loaded' of the game's program is used.
Lists: prev = list P as it is, then list K of the same program, which holds the things of P in the opposite order. Strict simulator (my copy spe_n); models' filter against the game's program"""
import sys,re; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
A=sys.argv[1:]; N=A[0] if A else '3'; R='@BO3@/build/wf2/sim/near/v4/run/'; L2='@BO3_WSL@/build/wf2/attack_models_b/lit2/run/'; S2='@BO3_WSL@/build/wf2/attack_models_b/sim/run/'
JOBS=[('depth',29,30),('depth',30,29),('depth',29,24),('depth',30,24),('depth',30,31),('depth',29,25),('sm',1,8),('sm',8,1),('bsp',0,7),('bsp',7,0),('lit',2,13),('lit',13,2)]
sel=A[1].split(',') if len(A)>1 else None; fix=A[2] if len(A)>2 else '0'
for name,plain in (('r20','r20c33'),('fire','fire33')):
    sc=Scene(name,True); m=sc.m; t=''
    for l in open('@BO3@/build/wf2/attack_models_b/lit2/run/%s.txt'%plain):
        f=l.split(); t+=('%s'%f[0] if f[0].startswith('/') or f[0]=='-' else L2+f[0])+' '+' '.join(f[1:])+'\n'
    for job,P,K in JOBS:
        if sel and job not in sel: continue
        a,b=sc.cmd(P)[3],sc.cmd(K)[3]; ka,n=m.u(a),m.u(a+4); kb,nb=m.u(b),m.u(b+4); X=m.arr(ka,2*n).reshape(-1,2)[::-1]; T='%s_%s_%d_%d'%(name,job,P,K)
        if not n: print(name,job,P,K,'empty'); continue
        free=0x2d00000                                            # an own place for the turned list (memory behind the program, not in the snapshot files: its own region)
        open(R+T+'.keys','wb').write(np.ascontiguousarray(X).astype('>u4').tobytes()+bytes(256)); open(R+T+'.rec','wb').write(struct.pack('>2I',free,n))
        open(R+T+'.txt','w',newline='\n').write('%s %x %x 0\n%s %x 8 0\n'%(W(R)+T+'.keys',free,(8*n+15)&~15,W(R)+T+'.rec',b)+t)
        img=(L2+'lit_o.img',L2+'lit_n3456.img',L2+'lit.bin') if job=='lit' else (S2+job+'_o.img',S2+job+'_n.img',S2+'filt.bin')
        r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 200 ./../spe_n %s.txt %s %d 0 %s %s %s@d98000 %s %s vb=1 print=2 prev=%d fixn=%s 2>&1'%(W(R),T,job,K,img[0],img[1],img[2],N,'sw=0x3d' if job=='lit' else '',P,fix)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
        o=r.stdout; w=re.search(r'with filter .*?draws (\d+).*?triangles (\d+) -> (\d+)',o); g=re.search(r'original errors:(.*?)with filter ',o,re.S); u=sum(int(x) for x in re.findall(r'(\d+) x (?:depends on unknown data|unknown data sent) in the game',g[1])) if g else -1
        E=[re.sub(r'\s+',' ',l.strip())[:120] for l in o.split('\n') if ' x ' in l and 'outside of own' not in l and 'changed code' not in l and 'depends on unknown' not in l and 'unknown data sent in the game' not in l]
        print('%-4s %-5s list %2d behind %2d (%4d things, first = last of before): %s; result %d, draws %s, triangles %s -> %s; kept data read by the game: %d; %s'%(name,job,K,P,n,'WRONG' if 'other command' in o or 'other content' in o.split('with filter')[-1] else 'no other command',r.returncode,w and w[1],w and w[2],w and w[3],u,' | '.join(E)))
