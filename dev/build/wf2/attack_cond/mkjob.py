"""mkjob.py prog name [ls=word ...]: translates one version of a drawing job (prog = lit, bsp, depth) to C and builds /tmp/ac/<name> in WSL; ls hex = address inside the image; +file.bin@address = own code behind the image"""
import sys, os, re, struct, subprocess, hashlib
H='@BO3@/build/wf2/sim/cond/'; R='@BO3@/build/wf2/attack_cond/run/'; prog=sys.argv[1]; name=sys.argv[2]; a=sys.argv[3:]; img,ENTRY,DESC,SIG={'lit':('@BO3@/build/spe/r_draw_lit.bin',0x1c468,0xe0cd60,0x22338),'bsp':('@BO3@/build/wf2/mem/r_draw_lit_bsp.bin',0xe7b8,0xe0cd90,0x14530),'depth':('@BO3@/build/spe/r_draw_depth.bin',0x12028,0xe0cdf0,0x17d00)}[prog]
d=bytearray(open(img,'rb').read())
for x in [q for q in a if q[0]=='+']:
    f,k=x[1:].split('@'); k=int(k,16); q=open(f,'rb').read(); assert k+len(q)<=len(d) or k>=len(d) and k%4==0; d+=bytes(max(0,k+len(q)-len(d))); d[k:k+len(q)]=q; print('%x: %d bytes of %s'%(k,len(q),f))
for x in [q for q in a if q[0]!='+']: k,v=x.split('='); k=int(k,16); print('%x: %08x -> %s'%(k,struct.unpack_from('>I',d,k)[0],v)); struct.pack_into('>I',d,k,int(v,16))
if prog=='lit': struct.pack_into('>2I',d,0x1e460,0x40800003,0x35000000)
b=R+name+'.img'; open(b,'wb').write(d); c=R+name+'_all.c'
print(subprocess.run([sys.executable,H+'spusim2.py',c,b+'@4000'],capture_output=True,text=True,env=dict(os.environ,PYTHONIOENCODING='utf8')).stdout.strip())
L=[l for l in open(c,encoding='utf8').read().split('\n') if l.startswith('case ')]; os.remove(c); P={}
for l in L: P.setdefault(int(l.split(':')[0][5:],16)>>12,[]).append(l)
O=[]; os.makedirs(R+'c',exist_ok=True)
# 'lit': the function 1e460 asks SPURS (a flag of the kernel, not in the snapshot); the other jobs have 'return 0' there
for k,v in P.items():
    t='#include "../spusim.h"\n#undef BR\n#undef STOP\n#undef BAD\n#define STOP(a) do { stopat = a; *ret = 1; return 0; } while (0)\n#define BAD(a, m) do { printf("unbekannt %%s bei %%#x\\n", m, a); *ret = -1; return 0; } while (0)\n#define BR(t) do { cyc += 18; taken++; lastpipe = 1; pc = (t); if (pc >> 12 == 0x%x) goto top; return pc; } while (0)\nu32 run_%02x(u32 pc, int *ret) { Q T; const Q Z={{0}}; u32 x; int i; (void)x; (void)i; (void)Z; top: switch(pc) {\n%s\n} return 0x%x; }\n'%(k,k,'\n'.join(v),(k+1)<<12)
    n='%02x_%s'%(k,hashlib.md5(t.encode()).hexdigest()[:10]); O.append(n)
    if not os.path.exists(R+'c/'+n+'.c'): open(R+'c/'+n+'.c','w',newline='\n').write(t)
K=sorted(P)
open(R+name+'_main.c','w',newline='\n').write('#include "spusim.h"\n#define SIGPC %#x\n'%SIG+''.join('u32 run_%02x(u32,int*);\n'%k for k in K)+'int run(u32 pc) { int ret = 0; for (;;) { if (pc == SIGPC) { stopat = 0x3fffc; return 1; } /* signal "list finished": not in the snapshot */ if (pc == 0x3fffc) { stopat = pc; return 1; } switch (pc >> 12) {\n'+''.join('case 0x%x: pc = run_%02x(pc, &ret); break;\n'%(k,k) for k in K)+'default: printf("kein Code bei %#x\\n", pc); return -1; } if (ret) return ret; } }\n')
sh='W=/tmp/ac; mkdir -p $W; cd @BO3_WSL@/build/wf2/attack_cond/run && for f in %s; do [ -f $W/$f.o ] || gcc -O1 -w -fno-stack-protector -c -o $W/$f.o c/$f.c || exit 1; done; gcc -O1 -w -I. -DIMG=\\"%s.img\\" -o $W/%s -DENTRY=%#x -DDESC=%#x @BO3_WSL@/build/wf2/sim/cond/jobsim.c %s %s_main.c -lm && ls -la $W/%s'%(' '.join(O),name,name,ENTRY,DESC,' '.join('$W/%s.o'%o for o in O),name,name)
open(R+name+'.sh','w',newline='\n').write(sh+'\n')
r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_cond/run/%s.sh'%name],stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')); print(r.stdout,r.stderr)
