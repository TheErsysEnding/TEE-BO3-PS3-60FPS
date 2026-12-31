"""grepdis.py regex [from to]: search in the disassembly of the whole program (lines 'addr: text')"""
import re, sys, mmap
P='@BO3@/build/dis12.txt'
def grep(rx,lo=0,hi=1<<32):
    f=open(P,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); out=[]
    for q in re.finditer(rb'(?m)^ ?([0-9a-f]+): ([^\n]*)$',m) if 0 else re.finditer(rb'(?m)^ *([0-9a-f]+): ([^\n]*?'+rx.encode()+rb'[^\n]*)',m):
        a=int(q.group(1),16)
        if lo<=a<hi: out.append((a,q.group(2).decode()))
    return out
if __name__=='__main__':
    lo,hi=(int(x,16) for x in sys.argv[2:4]) if len(sys.argv)>3 else (0,1<<32)
    for a,l in grep(sys.argv[1],lo,hi): print('%x %s'%(a,l))
