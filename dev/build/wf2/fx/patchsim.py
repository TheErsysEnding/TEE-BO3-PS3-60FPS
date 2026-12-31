"""takes the current simulator of the sim agent into fx/sim and puts my option '-q file steps' in (records per 2x2 block: which pixels, alpha, brightest colour, changed or not)"""
import shutil, re, os
S='@BO3@/build/wf2/sim/'; D='@BO3@/build/wf2/fx/sim/'
for f in os.listdir(S):
    if f.endswith(('.c','.h')) and not f.startswith(('test','fpotest')): shutil.copy(S+f,D+f)
old=open('@BO3@/build/wf2/fx/sim_old/raster.h',encoding='utf8').read().split('\n'); r=open(D+'raster.h',encoding='utf8').read()
l53=old[52]; l57=old[56]; l64=old[63]; assert 'typedef struct { u32 no; u16 x, y;' in l53 and 'static QRec qr[16]' in l57 and 'fwrite(qr' in l64
print('old lines around:'); print(old[51][:200]); print(old[53][:260]); print(old[55][:300]); print(old[57][:300]); print(old[61][:300]); print(old[62][:300]); print(old[64][:200])
def rep(s,a,b,n=1): assert s.count(a)>=1,a[:80]; return s.replace(a,b,n)
r=rep(r,'typedef struct { int minx','typedef struct { int minx') if 'typedef struct { int minx' in r else r
k=r.index('static void flush(Job *J, Th *t) {'); r=r[:k]+l53+'\n'+r[k:]
a='    for (j = 0; j < nq; j++) for (k = 0; k < 4; k++) if (t->cov[j] >> k & 1) {'; k=r.index(a,r.index('static void flush(Job *J, Th *t) {')); r=r[:k]+l57+'\n'+r[k:]
b=r[k:]; b=rep(b,'t->c.zpass++;','t->c.zpass++; if (qon) qr[j].vis |= 1 << k;'); b=rep(b,'if (!cwrite(s, x, y, o)) t->c.same++;','if (!cwrite(s, x, y, o)) t->c.same++; else if (qon) qr[j].chg |= 1 << k;')
e='"visible", o, was); }\n'; b=rep(b,e,e+l64+'\n'); r=r[:k]+b
open(D+'raster.h','w',encoding='utf8',newline='\n').write(r)
c=open(D+'rsxsim.c',encoding='utf8').read()
c=rep(c,'idn = D->no; ','idn = D->no; if (qfile && c->id == 0) idn = D->sdraw; ')
c=rep(c,'else if (!strcmp(a, "-rec")) o_rec = 1;','else if (!strcmp(a, "-q")) { qfile = fopen(v[++i], "wb"); for (q = strtok(v[++i], ","); q; q = strtok(0, ",")) qsteps |= 1ull << atoi(q); o_threads = 1; } else if (!strcmp(a, "-rec")) o_rec = 1;')
open(D+'rsxsim.c','w',encoding='utf8',newline='\n').write(c); print('patched')
