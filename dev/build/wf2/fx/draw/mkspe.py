"""mkspe.py: assembles fxjob.S and writes spe.json: [[address in the main program, old word, new word]] for the job fx_draw (image at ce1900)"""
import re, subprocess, json, struct
D='@BO3@/build/wf2/fx/draw/'; IMG=0xce1900
S=open(D+'fxjob.S',encoding='utf8').read()
r=subprocess.run(['wsl','-e','sh','-c','cd @BO3_WSL@/build/wf2/fx/draw && /usr/local/ps3dev/spu/bin/spu-as -o /tmp/fxjob.o fxjob.S && /usr/local/ps3dev/spu/bin/spu-objcopy -O binary /tmp/fxjob.o fxjob.bin && /usr/local/ps3dev/spu/bin/spu-objdump -d /tmp/fxjob.o'],stdin=subprocess.DEVNULL,capture_output=True,text=True); print(r.stdout,r.stderr)
w=struct.unpack('>%dI'%(len(open(D+'fxjob.bin','rb').read())//4),open(D+'fxjob.bin','rb').read()); A=[]; p=None
for l in S.split('\n'):
    m=re.match(r'/\* @([0-9a-f]+) \*/',l)
    if m: p=int(m[1],16); continue
    if l.startswith('\t') and not l.startswith('\t.'): A.append(p); p+=4
assert len(A)==len(w),(len(A),len(w))
B=open('@BO3@/build/wf2/fx/spj/fx_draw.bin','rb').read(); E=open('@BO3@/input/EBOOT.elf','rb').read(); O=[]
for a,x in zip(A,w):
    o=struct.unpack_from('>I',B,a)[0]; assert struct.unpack_from('>I',E,IMG+a-0x10000)[0]==o; O.append([IMG+a,'%08x'%o,'%08x'%x]); print('%x  %x: %08x -> %08x'%(a,IMG+a,o,x))
json.dump([['%x'%a,o,n] for a,o,n in O],open(D+'spe.json','w',newline='\n')); print(len(O),'words'); print('mkfx:',' '.join('%x=%s'%(a-IMG,n) for a,o,n in O))
