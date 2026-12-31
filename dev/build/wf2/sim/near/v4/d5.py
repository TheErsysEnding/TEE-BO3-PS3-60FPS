"""d5.py from to: disassembly of the figure version of r_draw_lit (order, lit5), addresses of the running program (4000 = start)"""
import re,sys
L=open('@BO3@/build/wf2/attack_order4/run/lit5.dis',encoding='utf8',errors='replace').read().split('\n'); D=0
for l in L[:12]: pass
R=[(int(x,16),int(y,16)) for x,y in zip(sys.argv[1::2],sys.argv[2::2])]
first=None
for l in L:
    m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)',l)
    if not m: continue
    q=int(m[1],16); first=q if first is None else first
    for a,b in R:
        if a<=q<b: print('%5x %s %s'%(q,m[2].replace(' ',''),re.sub(r'\s+',' ',m[3])))
print('file begins with',hex(first))
