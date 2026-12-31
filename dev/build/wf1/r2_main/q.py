from base import *
for snap in ('fire','r20c'):
    m = mk(snap,'main'); print(snap)
    for q in (0xe46750,0xe46790,0xe467d0,0xe46810,0xe46850,0xe46890): print('queue %x: +48 (queued) %d, +52 mask %x' % (q, m.r32(q+48), m.r32(q+52)))
    n = m.r32(0xe46700); w = m.r32(0xded9f8); print('workers', n, 'thread bits', hex(m.r32(0xdeda00)))
    for i in range(n): print(' worker %d at %x: bit %x idx %d own queue mask %x flags40 %x list %s' % (i, w+160*i, m.r32(w+160*i+36), m.r32(w+160*i+40), m.r32(w+160*i+48+52), m.r32(w+160*i+40), ['%x'%m.r32(w+160*i+112+4*k) for k in range(8)]))
    print('spe queues', ['%x'%m.r32(m.r32(0xded9fc)+160*i+100) for i in range(16)])
