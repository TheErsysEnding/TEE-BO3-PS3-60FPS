import sys,struct; import numpy as np; sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch']
from seg import off
u=lambda f,a: struct.unpack('>I',f[off(f,a):off(f,a)+4].tobytes())[0]
F={'zm_t35s':'@BO3@/build/patch/zm_t35s.elf','bo3zmt35s':'@BO3@/build/bo3zmt35s.elf','mine in all19':'@BO3@/build/wf2/attack_order4/patchtest/out.elf'}
L5=open('@BO3@/build/wf2/attack_order4/live4/r_draw_lit.bin','rb').read(); L0=open('@BO3@/build/wf2/attack_order4/bin/lit0.bin','rb').read(); S5=open('@BO3@/build/wf2/attack_order4/live4/r_model_skin.bin','rb').read()
for n,p in F.items():
    f=np.memmap(p,'u1','r'); d=f[off(f,0xb81e80):off(f,0xb81e80)+len(L5)].tobytes(); s=f[off(f,0xbde180):off(f,0xbde180)+len(S5)].tobytes(); w=lambda b: np.frombuffer(b[:len(b)//4*4],'>u4')
    print(n,'switch word b836c4 %08x'%u(f,0xb836c4),'words that differ: from my live program',int((w(d)!=w(L5)).sum()),'from the original',int((w(d)!=w(L0)).sum()),'; r_model_skin: from my live program',int((w(s)!=w(S5)).sum()))
    x=np.flatnonzero(w(d)!=w(L5))*4; R=[]
    for v in x:
        if R and v-R[-1][1]<=32: R[-1][1]=v
        else: R.append([v,v])
    print('    differs from the live program at',['%x-%x'%tuple(r) for r in R][:14])
