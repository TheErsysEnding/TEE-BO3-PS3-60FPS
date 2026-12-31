# python show.py from to [from to ...]  - compact listing without the noise
import sys,re; sys.path.insert(0,'@BO3@/src'); import d
A=[int(x,16) for x in sys.argv[1:]]; n=6
for lo,hi in zip(A[::2],A[1::2]):
    o=['%x %s'%(x&0xffff,d.line(x)) for x in range(lo,hi,4) if not re.match(r'(nop|std r\d+,\d+\(r1\)|ld r(1[4-9]|2\d|3[01]),\d+\(r1\)|clrldi (r\d+),\3,32$)',d.line(x) or 'nop')]
    print('== %x'%lo)
    for i in range(0,len(o),n): print(' | '.join(x.ljust(27) for x in o[i:i+n]))
