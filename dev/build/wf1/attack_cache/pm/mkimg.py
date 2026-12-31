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
if __name__=='__main__':
    print('%08x %08x'%(old(0x1744),old(0x1338)))
    for e in (0,1):
        im,s=image(early=e); i2,s2=image2(e); print('take',e,hex(len(i2)),{k:hex(v) for k,v in s2.items() if not k.startswith('f')}); print('early' if e else 'nt',len(im),hex(len(im)),{k:hex(v) for k,v in s.items() if not k.startswith('f')})
