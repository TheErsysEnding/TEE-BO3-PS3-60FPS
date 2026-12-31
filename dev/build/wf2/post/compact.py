"""compact.py: the edge smoothing orders as passes, measured cycles beside them"""
import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/post')
import pbsets, cyc, re; from fx import asm, text, words
F=pbsets.FXS(); ms={'FX13 new':17.94,'FX13 order 8':17.94,'FX13 order 6':19.94,'FX13 order 3':19.95,'FX13 order 2':19.99,'FX13 order 10':19.99,'FX13 order 9':20.03,'FX13 order 5':20.03,'FX13 order 4':20.12,'FX13 order 7':20.89,'FX13 order 1':22.67}
def short(x):
    x=re.sub(r'\{([-0-9.e]+)(, [-0-9.e]+)*\}(\.[xyzw]+)?',lambda m:'K',x); x=x.replace(' tex0','').replace(' @n','').replace('_x4.X','*4').replace('_x8.X','*8').replace('_d2.X','/2').replace('_sat.X','s').replace('.X ',' ').replace('f[TEX0]','T0').replace('f[TEX1]','T1'); return x
if __name__=='__main__':
    for n in ms:
        b=F[n]; b=asm(b) if isinstance(b,str) else bytes(b); b=b[:words(b)[1]]; t=[short(x) for x in text(b)]; r=cyc.report(b).split('\n')[1:]; i=0; print('==',n,ms[n],'+%.1f'%(ms[n]-17.94))
        for l in r:
            k=len(l.split('|')); u=[q.strip().split()[0] if j else q.strip().split()[1] for j,q in enumerate(l.split('   names')[0].split('|'))]; print('   ',' | '.join('%s:%s'%(a,c) for a,c in zip(u,t[i:i+k])), l.split('names')[1]); i+=k
