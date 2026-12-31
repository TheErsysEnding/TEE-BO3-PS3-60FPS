"""form.py: searches the cheapest written form of an instruction (4 byte code or 16 bytes)"""
from lib import *; import tpl, asm, re, sys
def cost(l):
    p,_=asm.asm(l); L=tpl.instrs(p); n=0
    for q,w,k in L:
        e=tpl.encode((w[0]&~0x10000,)+tuple(w[1:])); n+=17 if e is None else 4+(2 if e[1] is not None else 0)
    return n
if __name__=='__main__':
    for l in sys.stdin.read().split('\n'):
        if l.strip(): print('%3d  %s'%(cost(l),l))
