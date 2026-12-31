"""spex.py file from to : compact print of a disassembly part"""
import sys,re
f,a,b=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16); o=[]
for l in open('@BO3@/build/wf2/mem/'+f,encoding='utf8',errors='replace'):
    m=re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t?(.*)',l)
    if not m: continue
    x=int(m[1],16)
    if a<=x<b: o.append('%x: %s'%(x,re.sub(r'\s+',' ',m[3].split('#')[0]).strip()))
w=34
for i in range(0,len(o),4): print(' | '.join('%-*s'%(w,s[:w]) for s in o[i:i+4]))
