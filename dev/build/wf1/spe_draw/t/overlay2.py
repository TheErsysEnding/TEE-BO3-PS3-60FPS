# the overlay of our build (d3ba80, 3200 bytes at 27000 in r_draw_depth): every address of the image it uses
import sys, re, struct, subprocess, json; sys.path[:0]=['@BO3@/build/wf1/spe_draw/sim','@BO3@/build/wf1/spe_draw']
from sim import segm, T35, D
B='@SDK@/cell/host-win32/spu/bin/spu-lv2-'
def mem(a,n):
    for v,(f,ms) in segm(T35).items():
        if v<=a<v+ms: return (f+bytes(max(0,ms-len(f))))[a-v:a-v+n]
b=mem(0xd3ba80,0x3200); open(D+'t/ov.bin','wb').write(b); open(D+'t/ov.ld','w',newline='\n').write('OUTPUT_FORMAT("elf32-spu")\nSECTIONS { .text 0x27000 : { t/ov.o(.data) } }\n')
open(D+'t/ov.s','w',newline='\n').write('.text\n.globl _start\n_start:\n'+''.join('.long 0x%08x\n'%w for w in struct.unpack('>%dI'%(len(b)//4),b)))
def run(*a):
    r=subprocess.run(a,capture_output=True,text=True,cwd=D); assert r.returncode==0,r.stderr[-1500:]; return r.stdout
run(B+'as.exe','-o','t/ov.o','t/ov.s'); run(B+'ld.exe','-Ttext','0x27000','-o','t/ov.elf','t/ov.o'); out=run(B+'objdump.exe','-d','t/ov.elf'); T={}
for l in out.splitlines():
    m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} ){4}\s*(.*)$',l)
    if m: T[int(m[1],16)]=re.sub(r'<.*>','',m[2]).strip()
json.dump({'%x'%a:t for a,t in T.items()},open(D+'t/ov.json','w'),indent=0)
R={}
for a,t in T.items():
    g=re.match(r'(br\w*|hbrr)\s+(.*)$',t)
    if g:
        x=re.findall(r'(?:0x)?([0-9a-f]+)$',t.split(',')[-1].strip().split('\t')[0].strip())
        if x:
            v=int(x[0],16)&0x3ffff
            if not 0x27000<=v<0x2a230: R.setdefault(v,[]).append((a,g[1]))
    g=re.match(r'(ila|lqa|stqa|lqr|stqr)\s+\$\d+,(?:0x)?([0-9a-f]+)',t)
print(len(T),'instructions'); print('branches out of the overlay:'); 
for v,q in sorted(R.items()): print('  %x <- %s'%(v,' '.join('%x:%s'%x for x in q[:8])))
W={}
for a,t in T.items():
    g=re.match(r'(ila|lqa|stqa|lqr|stqr)\s+\$?\w+,\s*(0x[0-9a-f]+|\d+|[0-9a-f]+)\b',t)
    if g:
        s=g[2]; v=int(s,16) if s.startswith('0x') or re.search('[a-f]',s) else int(s)
        if 0x4000<=v<0x27000: W.setdefault(v,[]).append('%x:%s'%(a,t))
print('addresses of the image:'); print('\n'.join('  %x <- %s'%(v,' | '.join(q[:4])) for v,q in sorted(W.items())))
