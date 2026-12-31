"""dead.py prog: code of an SPE program that nothing reaches from its start (calls, branches, address constants inside reached code, words of the data part)"""
import sys,re,struct,collections
sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); import spefn
def run(prog, codeend, verbose=1):
    L=spefn.rd(prog); A={a:(w,o,g) for a,w,o,g in L}; B=open('@BO3@/build/spe/%s.bin'%prog,'rb').read()
    seen=set(); todo=[0]; why={}
    for i in range(codeend,len(B)-3,4):
        v=struct.unpack_from('>I',B,i)[0]
        if 0x4000<=v<0x4000+codeend and (v&3)==0: todo.append(v-0x4000); why[v-0x4000]='data %x'%i
    for i in range(0,codeend,4):                      # jump tables between the code: 8 or more code addresses in a row
        n=0
        while i+4*n+4<=codeend and 0x4000<=struct.unpack_from('>I',B,i+4*n)[0]<0x4000+codeend and struct.unpack_from('>I',B,i+4*n)[0]&3==0: n+=1
        if n>=8:
            for k in range(n): todo.append(struct.unpack_from('>I',B,i+4*k)[0]-0x4000)
    while todo:
        a=todo.pop()
        while a in A and a not in seen and a<codeend:
            seen.add(a); w,o,g=A[a]
            if o=='ila':
                v=g.split(',')[-1]; v=int(v) if v.isdigit() else 0
                if 0x4000<=v<0x4000+codeend and (v&3)==0: todo.append(v-0x4000); why.setdefault(v-0x4000,'ila at %x'%a)
            if o in('br','bra'): todo.append(int(g.split(',')[-1],16)); break
            if o in('bi','iret'): break
            if o in('brsl','brasl') or (o.startswith('br')):
                t=g.split(',')[-1]
                if re.match(r'0x[0-9a-f]+$',t): todo.append(int(t,16)); why.setdefault(int(t,16),'from %x'%a)
            a+=4
    runs=[]; cur=None
    for a in range(0,codeend+4,4):
        if a not in seen and a<codeend:
            if cur is None: cur=a
        elif cur is not None: runs.append((cur,a)); cur=None
    T=spefn.fns(L)
    if verbose:
        print(prog,'reached',4*len(seen),'of',codeend)
        for s,e in runs:
            if e-s>=100: print('  %x..%x %d bytes  first: %s | functions inside called from %s'%(s,e,e-s,' ; '.join('%s %s'%A[x][1:] for x in range(s,s+16,4) if x in A),['%x<-%s'%(t,','.join('%x'%c for c in T[t][:4])) for t in sorted(T) if s<=t<e][:8]))
    return seen,runs
if __name__=='__main__': run(sys.argv[1], int(sys.argv[2],16))
