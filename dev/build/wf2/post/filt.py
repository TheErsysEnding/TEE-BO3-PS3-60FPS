"""filt.py: the table of the full screen filters (a7932c, 34 entries of 60 bytes)"""
import sys; sys.argv=['x','fire']
from pool2 import *
from whocalls import holders
for i in range(34):
    a=0xa7932c+60*i; w=u(a,15); 
    mats=[]
    if w[6]:
        for k in range(12):
            g=u(w[6]+4*k)
            if not g or not (0x10000<=g<0x40000000): break
            nm=name(u(g)) if u(g) else '?'
            mats.append('%x:%s'%(g,nm)); 
            if not w[2]&2: break
    print(i,name(w[0]),'flags',w[2],'stage',w[3],'params',w[4],'at %x'%w[5],'enabled %x -> %x'%(w[7],u(w[7]) or 0),'setup %x -> %x'%(w[8],u(w[8]) or 0 if w[8] else 0),'sampler',w[9],'pics',w[10:14],'last',w[14],mats[:8], 'word1 %x'%w[1])
print('dvars', '%x %x %x'%(u(0x1974678),u(0x197467c),u(0x197481c)))
