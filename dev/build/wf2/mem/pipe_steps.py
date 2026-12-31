"""pipe_steps.py rec T [lists] W...: gain of blocks inline per step for several queue lengths (model of pipe.py)"""
import sys
W=[int(x) for x in sys.argv[3:] if x.isdigit()]; sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2]]+(['lists'] if 'lists' in sys.argv else [])
src=open('@BO3@/build/wf2/mem/pipe.py',encoding='utf8').read().split("if 'calls' in sys.argv:")[0]
exec(compile(src,'pipe','exec'))
import collections
N=collections.defaultdict(collections.Counter)
for s,_,f,_ in L:
    for k in ('call','small','bones','jump','condition','words'): N[s][k]+=f.get(k,0)
print('gain in ms at 500 MHz (chip conditions already there): blocks with a program inline / small / bones')
print('step  calls small bones jumps  '+'  '.join('%22s'%('W=%d'%w) for w in W))
tot=[[0,0,0] for _ in W]
res=[]
for w in W:
    b=sim(W=w,cond=CC); res.append((b,sim(W=w,cond=CC,call=0),sim(W=w,cond=CC,small=0),sim(W=w,cond=CC,bones=0)))
for s in sorted(N):
    r=[]
    for i,(b,c,sm,bo) in enumerate(res):
        x=[(c[s]-b[s])/5e5,(sm[s]-b[s])/5e5,(bo[s]-b[s])/5e5]; r.append(' '.join('%+.3f'%v for v in x))
        for j in range(3): tot[i][j]+=x[j]
    if N[s]['call']+N[s]['small']+N[s]['bones']: print('%4d  %5d %5d %5d %5d  '%(s,N[s]['call'],N[s]['small'],N[s]['bones'],N[s]['jump'])+'  '.join('%22s'%x for x in r))
print(' sum                           '+'  '.join('%22s'%' '.join('%+.3f'%v for v in t) for t in tot))
