"""t_tall.py [snap,snap] [who,who]: build zm_talls (everything together) with my parts taken out one group after the other (old words of zm_t35s) against the full build: whole pictures, all memory"""
import sys, os; AA=sys.argv[1:]; os.environ['ELF']='@BO3@/build/patch/zm_talls.elf'; sys.argv=['x']
from tst import *; import elfs_w as W
G=W.PL; skip=[(0xd00000,0xdd0000),(0x2c90000,0x2ca0000)]
for snap in (AA[0] if AA else 'fire,r20c').split(','):
    for who in (AA[1] if len(AA)>1 else 'main,server').split(','):
        b=mach(snap,who); b.option('cleanstack',1); b.keep(); rb=go(b,who,snap)
        for name,keys in (('all of mine',['sys','spin','lob','occ','map','pbox','np2']),):
            a=mach(snap,who)
            for k in keys:
                for x in G[k]: q=int(x,16); a.w32(q,W.O.w(q))
            a.option('cleanstack',1); a.keep(); ra=go(a,who,snap); own={int(x,16)&~3 for k in keys for x in G[k]}
            d=[x for x in diff(a,b,skip) if x not in own]; al=[x for x in diff(a,b) if x not in own]
            print(snap,who,name,'out / in: %d / %d instructions, end %s / %s, %d words different %s; in the area of the parts %s'%(ra.n,rb.n,a.where(ra)[:8],b.where(rb)[:8],len(d),['%x..%x (%d)'%tuple(q) for q in groups(d)][:12],['%x..%x (%d)'%tuple(q) for q in groups([x for x in al if x not in d])][:12]),flush=True)
            a.close()
        b.close()
