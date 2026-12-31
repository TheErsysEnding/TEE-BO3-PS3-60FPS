"""prof.py [filt name]: cycles of the last run with prof=1 by function and by source line of the filter"""
import sys,re,collections,bisect
n=sys.argv[1] if len(sys.argv)>1 else 'orig'; F='@BO3@/build/wf2/attack_models_b/filt/'
P={int(a,16):int(b) for a,b in (l.split() for l in open('@BO3@/build/wf2/attack_models_b/sim/run/prof.txt'))}
S=sorted((int(l.split()[0],16),l.split()[2]) for l in open(F+n+'.sym') if len(l.split())==3 and l.split()[1] in 'tT'); A=[a for a,_ in S]
L={}; cur=None
for l in open(F+n+'.txt',encoding='utf8',errors='replace'):
    m=re.match(r'.*?([\w.]+\.[ch]):(\d+)',l)
    if m and not re.match(r'^\s*[0-9a-f]+:\t',l): cur=(m.group(1),int(m.group(2))); continue
    m=re.match(r'^\s*([0-9a-f]+):\t',l)
    if m: L[int(m.group(1),16)]=cur
fn=collections.Counter(); ln=collections.Counter(); game=0
for a,c in P.items():
    if a<0x27000: game+=c; continue
    i=bisect.bisect_right(A,a)-1; fn[S[i][1]]+=c; ln[L.get(a)]+=c
T=sum(fn.values()); print('game %.3f ms, filter %.3f ms'%(game/3.2e6,T/3.2e6)); print('  '.join('%s %.3f'%(k,v/3.2e6) for k,v in fn.most_common(16)))
src=open(F+n+'.c',encoding='utf8').read().split('\n')
for (k,v) in ln.most_common(int(sys.argv[2]) if len(sys.argv)>2 else 25): print('%.3f ms  %s  %s'%(v/3.2e6,k,(src[k[1]-1].strip()[:110] if k and k[0]==n+'.c' else '')))
