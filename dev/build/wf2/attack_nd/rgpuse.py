"""rgpuse.py: code that loads the slots of the built-in materials (1987000..1987300 = lis 408 + 28672..) that need the depth copy"""
import sys; from grepdis import grep; sys.argv=['x','fire']
import io, contextlib
b=io.StringIO()
with contextlib.redirect_stdout(b): import mats
S=mats.S; u=S.u32
slots={}
for a in range(0x1987000,0x1987400,4):
    v=u(a)
    if v in mats.MT: slots[a-0x1980000]=(v,mats.name(u(v)))
F={int(x,16) for x in '13800b0 137fde0 137fe58 137fe80 137fea8 137f958 137f980 137f7f0 137f818 137f868 137f890 137f8e0 137f908 137f930 137f9a8 137fa70 137fb10 137fb38 137fb60 137fbb0 137fc00 137fc50 137fcc8'.split()}
L=grep(r'\(r[0-9]+\)$',0x3b0000,0x480000)+grep(r'\(r[0-9]+\)$',0x980000,0x990000)
import re
H={}
for a,l in L:
    m=re.search(r'^(lwz|lwzx|ld|addic?) r\d+,(\d+)\(r\d+\)$',l)
    if m: H.setdefault(int(m.group(2)),[]).append(a)
for o,(v,n) in sorted(slots.items()):
    if v in F: print('%d %x %-40s'%(o,v,n),['%x'%a for a in H.get(o,[])])
