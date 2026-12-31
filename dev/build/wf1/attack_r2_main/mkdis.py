"""builds x_dis.pkl: text of every instruction that differs between the original and zm_t35s (both versions), and all own code of zm_t35s"""
import struct, subprocess, os, pickle, sys
H='@BO3@/build/wf1/attack_r2_main/'
def segs(e):
    ph=struct.unpack_from('>Q',e,32)[0]; n=struct.unpack_from('>H',e,56)[0]
    return [struct.unpack_from('>2I6Q',e,ph+56*i) for i in range(n)]
def text(p):
    e=open(p,'rb').read()
    for t,f,off,v,pa,fs,ms,al in segs(e):
        if t==1: return v,e[off:off+fs]
bo,to=text('@BO3@/input/EBOOT.elf'); bn,tn=text('@BO3@/build/patch/zm_t35s.elf'); print(hex(bo),len(to),hex(bn),len(tn))
n=min(len(to),len(tn)); A=[]
for i in range(0,n,4096):
    if to[i:i+4096]!=tn[i:i+4096]:
        for j in range(i,min(i+4096,n),4):
            if to[j:j+4]!=tn[j:j+4]: A.append(j+bo)
B=[a for a in range(bo+n,bn+len(tn),4)]
print('different',len(A),'behind',len(B))
blob=b''.join(to[a-bo:a-bo+4] for a in A)+b''.join(tn[a-bn:a-bn+4] for a in A+B)
m=[('o',a) for a in A]+[('n',a) for a in A+B]
open(H+'tmp_dis.bin','wb').write(blob)
p=subprocess.Popen(['wsl','-e','sh','-c','/usr/local/ps3dev/ppu/bin/ppu-objdump -D -b binary -m powerpc:common64 -EB @BO3_WSL@/build/wf1/attack_r2_main/tmp_dis.bin'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
R={'o':{},'n':{}}
for l in p.stdout:
    q=l.decode().rstrip('\n').split('\t')
    if len(q)>=3 and q[0].strip().endswith(':'):
        o=int(q[0].strip()[:-1],16); k,x=m[o//4]; w=struct.unpack_from('>I',blob,o)[0]; ins=q[2]+(' '+q[3] if len(q)>3 else '')
        if w>>26==18: d=w&0x3fffffc; d-=(d&0x2000000)<<1; ins='%s %x'%(['b','bl','ba','bla'][w&3],(d if w&2 else x+d))
        elif w>>26==16: d=w&0xfffc; d-=(d&0x8000)<<1; ins=ins.split()[0]+' '+(','.join(ins.split()[1].split(',')[:-1])+',' if ',' in ins.split()[1] else '')+'%x'%(x+d)
        R[k][x]=ins
p.wait(); pickle.dump(R,open(H+'x_dis.pkl','wb')); print(len(R['o']),len(R['n']))
