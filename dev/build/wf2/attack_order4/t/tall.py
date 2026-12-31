import sys,json,struct; sys.path[:0]=['@BO3@/src','@BO3@/src/layout']; import numpy as np; from seg import off
H='@BO3@/build/wf2/attack_order4/'; E=sys.argv[1] if len(sys.argv)>1 else '@BO3@/build/patch/zm_talls'; f=np.memmap(E+'.elf','u1','r'); J=json.load(open(E+'.parts.json')); P=J['parts'] if 'parts' in J else J
g=lambda a,n: f[off(f,a):off(f,a)+n].tobytes(); u=lambda a: struct.unpack('>I',g(a,4))[0]
print('parts',len(P)); q=P[[k for k in P if 'figlists' in k][0]]; print({k:v for k,v in q.items() if k!='places'})
F=json.load(open(H+'final/part.json'))['parts']['figlists']['places']; bad=0; sp={}
for a,o,w in F:
    x=u(int(a,16))
    if ' ' in w: sp[w]=x; t=(int(a,16)+((x&0x3fffffc)^0x2000000)-0x2000000)&0xffffffff; sp[w]='%x'%t
    else: bad+='%08x'%x!=w
print('my words in the build:',len(F),'wrong',bad,'jumps to',sp,'table of the parts',{k:q['sym'].get(k) for k in ('cull_view','cull_new','cull_prog','SWITCH')},'switch word',u(int(q['sym']['SWITCH'],16)))
c=int(q['sym']['cull_prog'],16); print('culling program the same as final/cull.bin:',g(c,15360)==open(H+'final/cull.bin','rb').read())
L=g(0xb81e80,132704); S=g(0xbde180,12608); m=open(H+'bin/lit5.bin','rb').read(); w=lambda b: np.frombuffer(b[:len(b)//4*4],'>u4'); d=(np.flatnonzero(w(L)!=w(m))*4).tolist(); R=[]
for v in d:
    if R and v-R[-1][1]<=32: R[-1][1]=v
    else: R.append([v,v])
print('drawing job: words different from mine',len(d),['%x-%x'%tuple(r) for r in R]); print('bone job: words different',int((w(S)!=w(open(H+'bin/skin5.bin','rb').read())).sum()))
open(H+'bin/littall.bin','wb').write(L); open(H+'bin/skintall.bin','wb').write(S); open(H+'bin/culltall.bin','wb').write(g(c,15360)); A=json.load(open(H+'bin/addr.json')); A['culltall']=c; json.dump(A,open(H+'bin/addr.json','w'))
e=max(int(p['at'],16)+p['size'] for p in P.values()); b=min(int(p['at'],16) for p in P.values()); print('code of all parts %x..%x'%(b,e)); k=np.fromfile; open(H+'bin/tall_code_%x.bin'%b,'wb').write(g(b,(e-b+127)&~127)); print('written tall_code_%x.bin %d bytes'%(b,(e-b+127)&~127))
print([(k,p['at'],p['size']) for k,p in P.items() if any(z in k for z in ('ilist','fx','marks','rain','lamp','late','nd'))][:14])
