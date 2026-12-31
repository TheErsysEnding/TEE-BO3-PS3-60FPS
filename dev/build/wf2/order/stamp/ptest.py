"""ptest.py config.json [hi=..]: complete program with the lead's tools: config + figure lists version 4 (attack_order4/final) + stamp; everything written into order/stamp/ptest. Checks every word, and that the program differs from the one without 'stamp' only in the words of the part"""
import sys, os, json, struct; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A=sys.argv[1:]; T='@BO3@/build/wf2/order/stamp/ptest/'; os.makedirs(T,exist_ok=True); os.environ['BUILD']='bo3zm19s'
sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch']; sys.argv=['x',T+'x']; import partlive as PL; assert PL.O==T
R='@BO3@/build/wf2/'; C=json.load(open(A[0])); old=[k for k,p in C['parts'].items() if any(x[0]=='419978' for x in p['places'])]; print('replaced:',old); [C['parts'].pop(k) for k in old]; C['parts']['figlists_figlists']=json.load(open(R+'attack_order4/final/part.json'))['parts']['figlists']
hi=int(next((x[3:] for x in A if x.startswith('hi=')),'d5ee80'),16); sys.argv=['mk20.py']; import mk20; F=[]; S=json.load(open(R+'order/stamp/part.json'))['parts']['stamp']
for k in (0,1):
    if k: C['parts']['stamp_stamp']=S
    json.dump(C,open(T+'cfg.json','w',newline='\n'),indent=1); f,J,n=mk20.make(T+'cfg.json',HI=hi); F.append((bytes(f),J))
from seg import off
f=F[1][0]; r=lambda f,a: f[off(f,a):off(f,a)+4].hex(); assert all(r(f,int(a,16))==w for a,o,w in S['places']); print('all',len(S['places']),'words of the stamp are in the program')
b=bytearray(12608); a0=off(f,0xbde180); b[:]=f[a0:a0+12608]; g=F[0][0]; c=g[off(g,0xbde180):off(g,0xbde180)+12608]; d=[i for i in range(0,12608,4) if b[i:i+4]!=c[i:i+4]]; P=[int(x[0],16)-0xbde180 for x in S['places']]; print('r_model_skin with and without: different words',len(d),'all of them words of the part:',set(d)<=set(P)); open(T+'skin.bin','wb').write(b)
m=[k for k in F[1][1] if 'figlists' in k][0]; print('culling program',F[1][1][m]['sym']['cull_prog'],'without',F[0][1][m]['sym']['cull_prog'],'part stamp',F[1][1].get('stamp_stamp')); open(T+'out.elf','wb').write(f)
