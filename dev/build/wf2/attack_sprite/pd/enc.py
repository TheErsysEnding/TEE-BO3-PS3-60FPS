"""enc.py: bytes of single instructions in the packed form (lines on stdin); used to choose registers and conditions with short codes"""
import sys; sys.path[:0]=['@BO3@/build/wf2/attack_sprite/pd','@BO3@/build/wf2/fx','@BO3@/build/wf2/fpload','@BO3@/src']; A=sys.argv[1:]; sys.argv=['x']
import tpl; from asm import asm
def size(l):
    p,c=asm(l+'\nMOV R1, R1'); q,_=asm('MOV R1, R1'); m=bytearray(p)
    for P in c.values():
        for x in P: m[16*x:16*x+16]=bytes(16)
    return len(tpl.pack(bytes(m)))-len(tpl.pack(q))
if __name__=='__main__':
    for l in sys.stdin:
        l=l.strip()
        if l: print('%3d  %s'%(size(l),l))
