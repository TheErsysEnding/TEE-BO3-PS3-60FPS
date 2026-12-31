"""mkimg.py: whole images of the kernel of the job queue: the old one + chosen small steps (steps.py) + nt.S at 2a00 -> o/img_<name>.bin. image(names, early) -> bytes"""
from mkpm import *
import steps
AT=0x2a00
def image(names=('pmread',),nt=True,early=False,k=None):
    code,Pt,s,b=steps.make(); im=bytearray(IMG)
    if any(n.startswith('k') for n in names): [struct.pack_into('>I',im,a-0xb0a100,w) for a,o,w in code]
    for n in names:
        for a,o,w in Pt[n]: assert struct.unpack_from('>I',im,a-0xb0a100)[0]==o; struct.pack_into('>I',im,a-0xb0a100,w)
    if not nt: return bytes(im),{}
    b,s=asm('nt.S',AT,['EARLY'] if early else []); assert s['nt']==AT; im+=bytes(AT-0xa00-len(im)); n=s['buf']-AT; im+=b[:n]; im+=bytes(-len(im)%16)     # the buffers behind it need not be loaded
    P=lambda a,w,o:(old(a)==o or sys.exit('word at %x'%a),struct.pack_into('>I',im,a-0xa00,w))
    P(0x1744,br(0x1744,s['nt'],1),0x337fbf80)
    if early: P(0x1338,br(0x1338,s['ld'],1),0x337fd000)
    return bytes(im),s
def image2(kn=False):
    """take.S: pmread + new way to the next job + program in advance (+ kn: polling)"""
    code,Pt,s,b=steps.make(); im=bytearray(IMG); P=lambda a,w,o:(old(a)==o or sys.exit('word at %x'%a),struct.pack_into('>I',im,a-0xa00,w))
    b,s=asm('take.S',AT,['KN'] if kn else []); assert s['tk']==AT; im+=bytes(AT-0xa00-len(im)); n=s['buf']-AT; im+=b[:n]; im+=bytes(-len(im)%16)
    P(0x24dc,0x32000600,0x08214394); P(0x1744,br(0x1744,s['tk'],1),0x337fbf80); P(0x1338,br(0x1338,s['ld'],1),0x337fd000)
    if kn: P(0x189c,br(0x189c,s['k1']),0x337e4680); P(0x1870,br(0x1870,s['p1']),0x337fcc00); P(0x1bc0,br(0x1bc0,s['q1']),0x337eba00); P(0x1970,0x23800000|((s['ctr']-0x1970)//4&0xffff)<<7|78,0x12000a0d)
    return bytes(im),s
def inplace(kn=False,ea=0xd44000):
    """the final form: the old image stays where it is, changed words + loader in it, the new code (take.S) lies at the address ea in main memory -> (image, extension, [(va, old, new)], symbols)"""
    i2,s=image2(kn); ext=i2[AT-0xa00:]; assert len(ext)%16==0 and len(ext)<16384; b,sl=asm('load.S',0x2710,['EAH=%d'%(ea>>16),'EAL=%d'%(ea&0xffff),'SIZE=%d'%len(ext)]); assert sl['ld0']==0x2710 and len(b)<=112; b+=bytes(112-len(b)); im=bytearray(i2[:0x1dc0])
    im[0x2710-0xa00:0x2780-0xa00]=b; assert old(0xa34)==br(0xa34,0x1c18,1); struct.pack_into('>I',im,0xa34-0xa00,br(0xa34,0x2710,1)); W=[(ls2va(a),old(a),struct.unpack_from('>I',im,a-0xa00)[0]) for a in range(0xa00,0x27c0,4)]
    return bytes(im),ext,[x for x in W if x[1]!=x[2]],s
if __name__=='__main__':
    print('%08x %08x'%(old(0x1744),old(0x1338)))
    for e in (0,1):
        im,s=image(early=e); i2,s2=image2(e); print('take',e,hex(len(i2)),{k:hex(v) for k,v in s2.items() if not k.startswith('f')}); print('early' if e else 'nt',len(im),hex(len(im)),{k:hex(v) for k,v in s.items() if not k.startswith('f')})
