"""chkm.py: the cost model against the console results of pb.py forms (colour correction, edge smoothing) and all block tests"""
import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/post')
import pbsets, cyc, json; from compact import ms; from fx import asm, words, text
B=lambda t: asm(t) if isinstance(t,str) else bytes(t)
C=pbsets.CCS(); D=json.load(open('@BO3@/build/wf2/post/res/forms.json')); F=pbsets.FXS()
X={**ms,'fxo original':19.86,'fxo original, TEX':19.93,'fxa numbers, short test, TEX':24.63,'fxb numbers, exact test':25.62,'fxb numbers, exact test, TEX':24.60,'fxc inputs, exact test, TEX':27.65}
def run(o={}, quiet=0):
    R=[]; bad=0
    for k,x in D.items():
        for n in k.split(' | '):
            if n in C:
                b=B(C[n]); c=cyc.cost(cyc.dec(b[:words(b)[1]],(1,)),o); v=x['passes']['12'][0]/.0576; g=text(b[:words(b)[1]])[0].endswith('tex0'); r=v-c-(3.35 if g else 3.05); R.append((n,v,c,r)); bad+=abs(r)>.2
    f=[(n,v,cyc.cost(cyc.dec(B(F[n])[:words(B(F[n]))[1]]),o)) for n,v in X.items()]
    if not quiet:
        print('colour correction, wrong:',[(n,round(v,2),c,round(r,2)) for n,v,c,r in R if abs(r)>.2]); [print('%-34s measured %.2f model %d  rest %.2f'%(n,v,c,v-c)) for n,v,c in f]
    return bad,f
if __name__=='__main__':
    run(); B2=cyc.bench(); w=[(k,s,x,cyc.cost(L)) for k,(s,L,x) in B2.items() if k!='tex abh x8']; w=[z for z in w if not(-1.45<z[2]-z[3]<.8 or abs(z[2]-z[3])<.03*z[2])]; print(len(w),'of',len(B2),'wrong')
    for z in w: print('   %-72s %-7s measured %6.2f model %5.1f'%(z[0][:72],z[1],z[2],z[3]))
