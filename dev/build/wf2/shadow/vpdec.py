import sys; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/vp']; from sm import *; from vpx import decode,text; from vplib import parse_block
m=M('frame1')
for a in (0x304e7950,0x30597210,0x31ba12f0):
    p=parse_block(m.u,a); print('%x'%a,'consts',{'%d.%s'%(k>>2,'xyzw'[k&3]):'%08x'%v for k,v in p[1].items()},'regs',[('%x'%x,'%x'%v) for x,v in p[2]],'words',p[3])
    for w in p[0]: print('   ',text(decode(w)))
