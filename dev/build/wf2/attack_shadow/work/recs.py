import mmap,struct
for sn in ('r20','fire'):
    f=open('@BO3@/logs/snap/%s/mem.bin'%sn,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    def r(a): return struct.unpack_from('>I',m,(72+a-0x10000) if a<0x30000000 else 52232288+a-0x30000000)[0]
    fb=r(0xe0be58); A,B=r(0x1997400+0xca508),r(0x1a8ac80+0xca508); P=r(fb+0xca508); v=0x1b7e510; vi=r(v+388); b=fb+0xda2d0+1872*vi+128
    print(sn,'block %x pool %x (A %x B %x) used %x view %d limit %x'%(fb,P,A,B,r(fb+0xda268),vi,r(0x1b7e508)))
    for t in range(20,32): print('  list',t,' '.join('%x'%((r(b+48*t+4*k)-P)&0xffffffff if P<=r(b+48*t+4*k)<P+0x400000 else r(b+48*t+4*k)) for k in range(12)))
    print('  free?', [hex(a) for a in range(0xd40000,0xd70000,0x2000) if m[72+a-0x10000:72+a-0x10000+0x2000]==bytes(0x2000)][:20])
