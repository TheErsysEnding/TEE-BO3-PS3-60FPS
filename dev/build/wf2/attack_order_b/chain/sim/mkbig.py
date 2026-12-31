"""mkbig.py name: compiles a big translated program in pieces (little memory), only pieces whose text has changed since the last time"""
import sys, re, os, subprocess, hashlib
n=sys.argv[1]; H='@BO3@/build/wf2/attack_order_b/chain/sim/'; t=open(H+n+'.c',encoding='utf8').read(); P=re.split(r'(?m)^(?=static int run_[0-9a-f]+\()',t); head=P[0]; body=P[1:]; last=body[-1]; k=last.index('static int (*const F[32])'); body[-1],tail=last[:k],last[k:]
D=H+n+'_p/'; os.makedirs(D,exist_ok=True); names=[]; todo=[]
for b in body:
    f=re.match(r'static int (run_[0-9a-f]+)',b)[1]; names.append(f); s=head+b.replace('static int run_','int run_',1); p=D+f+'.c'
    if not os.path.exists(p) or open(p,encoding='utf8').read()!=s: open(p,'w',encoding='utf8',newline='\n').write(s); todo.append(f)
s=head+''.join('int %s(u32 *);\n'%f for f in names)+tail; open(D+'main.c','w',encoding='utf8',newline='\n').write(s); todo.append('main')
O='/tmp/aobc_%s_p'%n; sh='mkdir -p %s && cd @BO3_WSL@/build/wf2/attack_order_b/chain/sim/%s_p && for f in %s; do gcc -O1 -w -I.. -c -o %s/$f.o $f.c || exit 1; done; '%(O,n,' '.join(todo),O)
sh+='for f in %s; do [ -f %s/$f.o ] || gcc -O1 -w -I.. -c -o %s/$f.o $f.c || exit 1; done; cd .. && gcc -O1 -w -I. -o /tmp/aobc_%s jobsim.c %s/*.o -lm && ls -l /tmp/aobc_%s'%(' '.join(names),O,O,n,O,n)
r=subprocess.run(['wsl','-e','sh','-c',sh],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); print(len(todo),'pieces compiled',r.stdout.strip()[-200:],r.stderr[-500:])
