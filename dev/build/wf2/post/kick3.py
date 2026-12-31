"""kick3.py: which functions write the put register (pointer at 19874e4), and are they called (directly) from the functions that really run between the first copy and our hook?"""
from t_cube import *
import collections
f=open('@BO3@/input/EBOOT.elf','rb').read(); ph=struct.unpack('>Q',f[32:40])[0]
for i in range(struct.unpack('>H',f[56:58])[0]):
    t,fl,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',f,ph+56*i)
    if t==1 and fl&1: base=va; code=struct.unpack('>%dI'%(fs//4),f[off:off+fs])
U=[base+4*i for i,w in enumerate(code) if w>>26==32 and w&0xffff==0x74e4]; print('loads with displacement 74e4:',[hex(x) for x in U][:40])
# functions = places behind a blr/b that begin with mflr / stdu; here simply: nearest 'mflr r0' or 'stdu r1' before
def begin(a):
    i=(a-base)//4
    while not (code[i]==0x7c0802a6 or code[i]>>16==0xf821): i-=1
    while code[i-1]==0x7c0802a6 or code[i-1]>>16==0xf821: i-=1
    return base+4*i
K=sorted({begin(x) for x in U}); print('functions:',[hex(k) for k in K])
# everything that runs between the two calls, noted by the interpreter: all targets of bl that are taken
import inspect
R=m.call(0x3d5ae0,vp)
print([n for n in dir(m) if not n.startswith('_')][:80]); m.close()
