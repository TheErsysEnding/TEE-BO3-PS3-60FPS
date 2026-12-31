"""st1.py snap site: what a step of the scene (call site in 16dee0) writes, which later steps read it, and which later steps write what it reads (steps recorded by r2_main/step.py)"""
import pickle, sys, collections
D='@BO3@/build/wf1/r2_main/'
snap,site=sys.argv[1],int(sys.argv[2],16); S=pickle.load(open(D+'steps_%s_16dee0.pkl'%snap,'rb'))
def ws(x): return {a+i for a,o,n in x for i in range(len(n)) if o[i]!=n[i]}
def rs(x): return {p for a,b in x for p in range(a>>4,(b+15)>>4)}
i=[k for k,s in enumerate(S) if s[0]==site][0]; W={a>>4 for a in ws(S[i][3])}; R=rs(S[i][2]); print('step %d of %d: %x -> %x reads %d pieces, changes %d pieces'%(i,len(S),S[i][0],S[i][1],len(R),len(W)))
for j in range(len(S)):
    if j==i: continue
    t=S[j]; rj=rs(t[2]); wj={a>>4 for a in ws(t[3])}; a,b,c=W&rj,R&wj,W&wj
    f=lambda s:' '.join('%x'%(x<<4) for x in sorted(s)[:8] if not 0xd0000000<=x<<4<0xd1000000)
    a={x for x in a if not 0xd0000000<=x<<4<0xd1000000}; b={x for x in b if not 0xd0000000<=x<<4<0xd1000000}; c={x for x in c if not 0xd0000000<=x<<4<0xd1000000}
    if a or b or c: print('  %s %x -> %x: reads mine %d [%s] | writes what I read %d [%s] | writes the same %d [%s]'%('before' if j<i else 'after ',t[0],t[1],len(a),f(a),len(b),f(b),len(c),f(c)))
