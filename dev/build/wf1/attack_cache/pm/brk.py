"""brk.py n: the test of the author with deliberate mistakes in the two steps: are they found?"""
import sys, struct; N=int(sys.argv[1]); sys.argv=['x','pmread,k1,k2',str(N),'31']
import pmtest as t
im0=t.image; W=lambda im,a: struct.unpack_from('>I',im,a-0xa00)[0]
def var(f):
    def image(names):
        im,ext=im0(names); im=bytearray(im); f(im); return bytes(im),ext
    return image
def s(a,w): return lambda im: struct.pack_into('>I',im,a-0xa00,w)
im,_=im0(['pmread','k1','k2']); print('k1 %08x brz %08x'%(W(im,0x2710),W(im,0x271c)))
B={'count read 4 bytes too early (+44)':s(0x2710,0x1c0b0203),'none of the queues is looked at when there IS a job (brnz)':s(0x271c,W(im,0x271c)|0x02000000),'SPURS never asked again (ctr is not counted up)':s(0x2758,0x40200000)}
for k,f in B.items(): print('--',k); t.image=var(f); t.main()
