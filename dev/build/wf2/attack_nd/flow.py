"""flow.py from to target: branches inside from..to that jump to targets >= target or leave the function; also blr"""
import sys,re; sys.path[:0]=['@BO3@/src']; import d
a,b=int(sys.argv[1],16),int(sys.argv[2],16)
for x,l in d.rng(a,b):
    m=re.search(r'\b(b[a-z+\-]*)\b.*0x([0-9a-f]+)$',l)
    if m and not m.group(1).startswith('bl') or l.startswith('blr') or 'bctr' in l:
        if m:
            t=int(m.group(2),16)
            if t<a or t>=b or (len(sys.argv)>3 and t>=int(sys.argv[3],16)): print('%x %s'%(x,l))
        else: print('%x %s'%(x,l))
