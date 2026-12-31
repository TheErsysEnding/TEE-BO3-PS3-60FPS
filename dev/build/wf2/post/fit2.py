"""fit2.py: options of cyc2.py against: the 32 orders of the colour correction, 17 forms of the edge smoothing, and the block tests / pieces of real programs of fpopt (whole test program minus frame)"""
import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/build/wf2/fpopt','@BO3@/src']
import json, pickle, os, itertools, cyc, cyc2, pbsets
from compact import ms; from fx import asm, words, text
import ir
B=lambda t: asm(t) if isinstance(t,str) else bytes(t)
def dec(b, cube=()):
    p=ir.load(b); L=cyc.dec(b,cube)
    for a,i in zip(p,L): i.sat=getattr(a,'sat',0); i.scale=getattr(a,'scale',0) or getattr(a,'sc',0)
    return L
C=pbsets.CCS(); F=pbsets.FXS(); D=json.load(open('@BO3@/build/wf2/post/res/forms.json')); CCV=[]; FXV=[]
for k,x in D.items():
    for n in k.split(' | '):
        if n in C: b=B(C[n]); b=b[:words(b)[1]]; CCV.append((n,x['passes']['12'][0]/.0576-(3.35 if text(b)[0].endswith('tex0') else 3.05),dec(b,(1,)),b))
for n,v in {**ms,'fxo original':19.86,'fxo original, TEX':19.93,'fxa numbers, short test, TEX':24.63,'fxb numbers, exact test':25.62,'fxb numbers, exact test, TEX':24.60,'fxc inputs, exact test, TEX':27.65}.items(): b=B(F[n]); b=b[:words(b)[1]]; FXV.append((n,v,dec(b),b))
def bench():
    import os; os.chdir('@BO3@/build/wf2/fpopt'); from fit7 import data
    D,F=data()
    for s,k,m,L,raw in D:
        for i in L:
            if i.op=='divsq': i.op='dsq'
    return D,F
def test(o, BD=None):
    c=sum(abs(v-cyc2.cyc(L,o))>.3 for _,v,L,_ in CCV); f=[v-cyc2.cyc(L,o) for _,v,L,_ in FXV]; fb=sum(abs(x)>.5 for x in f); fe=sum(abs(x) for x in f); r=[c,len(CCV),fb,round(fe,1)]
    if BD:
        D,F=BD; b0=cyc2.cyc(F[:-1],o); w=p=0; e=0
        for s,k,m,L,raw in D:
            if s=='textur': continue
            d=cyc2.cyc(L[:-1],o)-b0-m
            if s in ('n1','n2'): p+=abs(d)>max(.6,.03*m); e+=abs(d)
            else: w+=abs(d)>max(.8,.03*m)
        r+=[p,round(e,1),w]
    return r
if __name__=='__main__':
    BD=bench(); print('CC wrong, of, FX wrong, FX error, pieces wrong (31), error, other bench wrong of', len(BD[0])); print('default', test(cyc2.DEF,BD))
    for k in cyc2.DEF:
        if k in ('mode',): continue
        o=dict(cyc2.DEF); o[k]^=1; print('%-7s %d'%(k,o[k]), test(o,BD))
