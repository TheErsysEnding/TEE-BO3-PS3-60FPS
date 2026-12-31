"""kdis.py from to (local store addresses): listing of the job kernel, image b0a100 = local store a00"""
import re,sys
T={}
for l in open('@BO3@/build/wf1/r2_waitscene/kern_c.txt'):
    for m in re.finditer(r'(b0[0-9a-f]{4}) (.*?)(?=\s+b0[0-9a-f]{4} |$)',l.rstrip('\n')): T[int(m[1],16)-0xb0a100+0xa00]=m[2].strip()
a,b=int(sys.argv[1],16),int(sys.argv[2],16); o=[]; tg=set()
for x,t in T.items():
    m=re.match(r'(br\S*|bi\S*) .*?0x([0-9a-f]+)$',t)
    if m and not t.startswith('brsl'): tg.add(int(m[2],16)-0xb0a100+0xa00 if int(m[2],16)>0xb00000 else int(m[2],16))
def fl():
    global o
    if o: print('%x: '%o[0][0]+' | '.join(t for x,t in o)); o=[]
for x in range(a,b,4):
    t=T.get(x,'?')
    if x in tg: fl(); print('L%x:'%x)
    if t in('lnop','nop') or t.startswith('hb'): continue
    o.append((x,t))
    if t.startswith(('br','bi')) or sum(len(q[1])+3 for q in o)>200: fl()
fl()
