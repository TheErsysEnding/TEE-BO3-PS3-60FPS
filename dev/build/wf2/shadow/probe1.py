"""does the snapshot r20 hold the vertex and index data that the commands of hf0 name?"""
import mmap, struct, json
S='@BO3@/logs/snap/'
J=json.load(open(S+'r20/snap.json'))['regions']; f=open(S+'r20/mem.bin','rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
def rd(a,n):
    for r in J:
        b=int(r[0],16)
        if b<=a and a+n<=b+r[1]: return m[r[3]+a-b:r[3]+a-b+n]
    raise KeyError(hex(a))
for vo,io,n,fmt in ((0x0413b200,0x048a8c34,38,'f'),(0x0416b720,0x048ad6c2,6,'s'),(0x0416b720,0x048ad6ce,15,'s'),(0x0416b720,0x048ad6ec,18,'s')):
    I=struct.unpack('>%dH'%n,rd(0x30000000+io,2*n)); print('%x'%io,I[:24])
    for i in sorted(set(I))[:6]:
        print('   ',i,struct.unpack('>4f',rd(0x30000000+vo+16*i,16)) if fmt=='f' else struct.unpack('>4h',rd(0x30000000+vo+8*i,8)))
print(rd(0x304e7950-0,64).hex())
