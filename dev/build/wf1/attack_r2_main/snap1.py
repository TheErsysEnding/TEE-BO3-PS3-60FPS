import sys; sys.path.insert(0,'@BO3@/src/ppc'); import ppcrun
for s in ('r20c','fire'):
    m=ppcrun.Machine('@BO3@/build/patch/zm_t35s.elf',snap='@BO3@/logs/snap/'+s)
    r=m.r32
    print(s,'workers mask %x'%r(0xdeda00),'n %d'%r(0xe46700),'records %x'%r(0xded9f8),'e4670c %x sleeping e46710 %x'%(r(0xe4670c),r(0xe46710)),'stop %x'%m.read(0xe489b8,1)[0])
    b=r(0xded9f8)
    for i in range(10):
        a=b+160*i
        print('rec',i,'%x'%a,' '.join('%x'%r(a+k) for k in range(0,160,4)))
    for q in (0xe46750,0xe46790,0xe467d0,0xe46810,0xe46850,0xe46890,0xe46900):
        print('queue %x'%q,' '.join('%x'%r(q+k) for k in range(0,64,4)))
