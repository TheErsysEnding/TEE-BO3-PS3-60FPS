"""spelist.py name what..: name = r_draw_lit_bsp.. (disassembly), what = from-to (listing) or >addr (who calls or jumps there)"""
import re,sys
def lst(f):
    D={}
    for l in open('@BO3@/build/wf2/mem/'+f+'.txt',encoding='utf8'):
        m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)',l)
        if m: D[int(m.group(1),16)]=(m.group(2).replace(' ',''),m.group(3))
    return D
def show(D,a,b,n=3):
    r=[]
    for x in range(a,b,4):
        if x in D: r.append('%5x %s %-30s'%(x,D[x][0],D[x][1].split('#')[0].strip().replace('\t',' ')))
    for i in range(0,len(r),n): print('|'.join(r[i:i+n]))
if __name__=='__main__':
    D=lst(sys.argv[1])
    for w in sys.argv[2:]:
        if w[0]=='c':
            t=int(w[1:],16); print(w,[hex(a) for a,(q,s) in D.items() if re.search(r'^(br|hbr)\w*\s.*\b0x%x\b'%t,s) and not s.startswith('hbr')])
        else:
            a,b=[int(x,16) for x in w.split('-')]; show(D,a,b); print()
