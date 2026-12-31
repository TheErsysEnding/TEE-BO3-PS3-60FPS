import sys
R={}
for l in sys.stdin:
    if 'passes' not in l: continue
    k=l.split(' instr')[0].rsplit(None,1); g=k[1]; k=k[0].strip(); R.setdefault(k,{})[g]='%s/%s/%s'%(l.split('passes')[1].strip(),l.split('instr')[1].split()[0],l.split('regs')[1].split()[0])
G=[]
for v in R.values(): G+=[g for g in v if g not in G]
print('%-32s'%'passes/instructions/registers',' '.join('%-12s'%g for g in G))
for k,v in R.items(): print('%-32s'%k,' '.join('%-12s'%v.get(g,'') for g in G))
