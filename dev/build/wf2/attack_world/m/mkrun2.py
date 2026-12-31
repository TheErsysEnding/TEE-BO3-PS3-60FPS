"""mkrun2.py name image extra@address(hex)...: translates the image (local address 4000) and added code to C and builds the runner /tmp/attack_world/m/<name> in WSL (as mkrun.py, with sim2.c)"""
import sys, os, re, struct, subprocess, hashlib
H='@BO3@/build/wf2/shadow/'; R='@BO3@/build/wf2/attack_world/m/run/'; name=sys.argv[1]; img=sys.argv[2]; X=[x for x in sys.argv[3:] if '@' in x]; a=[x for x in sys.argv[3:] if '=' in x]
d=bytearray(open(img,'rb').read())
for x in a: k,v=x.split('='); k=int(k,16); print('%x: %08x -> %s'%(k,struct.unpack_from('>I',d,k)[0],v)); struct.pack_into('>I',d,k,int(v,16))
b=R+name+'.img'; open(b,'wb').write(d); c=R+name+'_all.c'
print(subprocess.run([sys.executable,H+'spusim2.py',c,b+'@4000']+X,capture_output=True,text=True,env=dict(os.environ,PYTHONIOENCODING='utf8')).stdout.strip())
L=[l for l in open(c,encoding='utf8').read().split('\n') if l.startswith('case ')]; os.remove(c); P={}
for l in L: P.setdefault(int(l.split(':')[0][5:],16)>>12,[]).append(l)
O=[]; os.makedirs(R+'c',exist_ok=True)
for k,v in P.items():
    t='#include "../spusim.h"\n#undef BR\n#undef STOP\n#undef BAD\n#define STOP(a) do { stopat = a; *ret = 1; return 0; } while (0)\n#define BAD(a, m) do { printf("unbekannt %%s bei %%#x\\n", m, a); *ret = -1; return 0; } while (0)\n#define BR(t) do { cyc += 18; taken++; lastpipe = 1; pc = (t); if (pc >> 12 == 0x%x) goto top; return pc; } while (0)\nu32 run_%02x(u32 pc, int *ret) { Q T; const Q Z={{0}}; u32 x; int i; (void)x; (void)i; (void)Z; top: switch(pc) {\n%s\n} return 0x%x; }\n'%(k,k,'\n'.join(v),(k+1)<<12)
    n='%02x_%s'%(k,hashlib.md5(t.encode()).hexdigest()[:10]); O.append(n)
    if not os.path.exists(R+'c/'+n+'.c'): open(R+'c/'+n+'.c','w',newline='\n').write(t)
K=sorted(P)
open(R+name+'_main.c','w',newline='\n').write('#include "spusim.h"\n'+''.join('u32 run_%02x(u32,int*);\n'%k for k in K)+'void poison(u32, u32); void enter(u32, u32); int run(u32 pc) { int ret = 0; u32 last = 0; for (;;) { if (last < 0x27000 && pc >= 0x27000 && pc != 0x3fffc) enter(last, pc); if (last >= 0x27000 && pc < 0x27000 && pc >= 0x4000) poison(last, pc); last = pc; if (pc == 0x17d00) { stopat = 0x3fffc; return 1; } /* signal "list finished": not in the snapshot */ if (pc == 0x3fffc) { stopat = pc; return 1; } switch (pc >> 12) {\n'+''.join('case 0x%x: pc = run_%02x(pc, &ret); break;\n'%(k,k) for k in K)+'default: printf("kein Code bei %#x\\n", pc); return -1; } if (ret) return ret; } }\n')
sh='W=/tmp/attack_world/m; mkdir -p $W; cd @BO3_WSL@/build/wf2/attack_world/m/run && for f in %s; do [ -f $W/$f.o ] || gcc -O1 -w -fno-stack-protector -c -o $W/$f.o c/$f.c || exit 1; done; gcc -O1 -w %s -I. -DIMG=\\"%s.img\\" -o $W/%s ../sim2.c %s %s_main.c -lm && ls -la $W/%s'%(' '.join(O),os.environ.get('SIMDEF',''),name,name,' '.join('$W/%s.o'%o for o in O),name,name)
open(R+name+'.sh','w',newline='\n').write(sh+'\n')
r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_world/m/run/%s.sh'%name],stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')); print(r.stdout,r.stderr)
