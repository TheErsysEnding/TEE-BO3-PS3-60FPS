"""further look-ahead places, live in the running game (measuring version of the finished build):
pretest2.py build | load tex|srv [S1 S2] | on|off tex|srv | ab tex,srv [rounds] | tune tex [rounds]"""
import sys,struct; sys.path.insert(0,'@BO3@/src')
from abw import *; import cload,ldfile
P='@BO3@/src/patch/'
G={'tex':(0xdcc000,'pre.S',[(0x4323f8,'l_432'),(0x431fd0,'l_431'),(0x43212c,'l_4321')]),
   'srv':(0xdcf000,'srv.S',[(0x3285e8,'l_3285'),(0x32883c,'l_3288'),(0x32889c,'l_3289'),(0x3270e4,'l_3270'),(0x327168,'l_3271')])}
E=open('@BO3@/build/patch/zm_all6.elf','rb').read(0xe00000)
old=lambda a:struct.unpack_from('>I',E,a-0x10000)[0]
br=lambda a,t:0x48000000|(t-a)&0x3fffffc
def make(g,s1=12,s2=8,at=None):
    s=open(P+G[g][1],encoding='utf8').read().replace('.set S1,12','.set S1,%d'%s1).replace('.set S2,8','.set S2,%d'%s2)
    if g=='srv': s=s.replace('.set KF,16','.set KF,%d'%(s1 if s1!=12 else 16)).replace('.set KD,2','.set KD,%d'%(s2 if s2!=8 else 2))
    s=s.replace(' .text\n',' .text\n.globl _start\n_start:\n',1); t='@BO3@/build/leaf/pre_%s.S'%g; open(t,'w',newline='\n').write(s)
    return cload.build([t],at or G[g][0],(),'pre_'+g)
def words(g,sym,on): return '; '.join('code %x %08x'%(a,br(a,sym[n]) if on else old(a)) for a,n in G[g][2])
if __name__=='__main__':
    c=sys.argv[1]; gs=sys.argv[2].split(',') if len(sys.argv)>2 else ['tex','srv']; A=[int(x) for x in sys.argv[3:]]
    if c=='build':
        for g in gs: b,s=make(g,*A); print(g,len(b),{n:hex(s[n]) for _,n in G[g][2]},[hex(old(a)) for a,_ in G[g][2]])
        sys.exit(0)
    f=ftp()
    for g in gs:
        if c=='load':
            b,s=make(g,*A); print(g,len(b),send(f,words(g,s,0),20,2).strip()[-40:]); print(ldfile.load(f,[(G[g][0],b)]).strip()[-40:]); print(send(f,words(g,s,1),20,2).strip()[-40:])
        else:
            b,s=make(g)
            if c in('on','off'): print(g,send(f,words(g,s,c=='on'),20,2).strip()[-40:])
            if c=='ab': print(g); abw(f,[('ohne',words(g,s,0)),('mit Vorausladen',words(g,s,1))],A[0] if A else 24); send(f,words(g,s,1),20,2)
    f.quit()
