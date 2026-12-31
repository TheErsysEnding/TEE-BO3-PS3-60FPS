"""clouds.py: all vertex programs of the map in memory that read the numbers of a particle cloud (c[388] = 2x2 size matrix, c[389] = direction)"""
import sys; sys.path[:0]=['@BO3@/build/wf2/vp']
sys.argv=['x']+sys.argv[1:]
from scanall import findall; from vplib import *; import vpx
s=Mem().snap(sys.argv[1]) if sys.argv[1]!='heap' else Mem().heap()
P=findall(s); print(len(P),'programs')
for a,(W,C,O,n) in sorted(P.items()):
    use=set(); T=[]
    for w in W:
        q=(w[1]>>12)&0x3ff if 0 else None
        i=vpx.decode(w); t=vpx.text(i); T.append(t)
        import re
        use|={int(x) for x in re.findall(r'c\[(\d+)\]',t)}
    if use&{386,387,388,389,390,391}: print('%x'%a,'instructions',len(W),'reads',sorted(use),O[:4],{k:hex(v) for k,v in list(C.items())[:12]})
    if len(sys.argv)>2 and '%x'%a==sys.argv[2]: print('\n'.join(T))
