import sys,re; sys.path.insert(0,'@BO3@/src')
from abw import *; import ldfile, cload; P='@BO3@/src/patch/'
AT,WORK=0xdca000,0x2c98000; b,s=cload.build([P+'cullstat.S',P+'cullstat.c'],AT,['WORK=%#x'%WORK],'cullstat'); f=ftp()
b_=lambda a,t: 0x48000000|(t-a)&0x3fffffc
ldfile.load(f,[(WORK,bytes(400)),(AT,b)]); ldfile.load(f,[ldfile.words(0x985658,b_(0x985658,s['h_sphere'])),ldfile.words(0x985580,b_(0x985580,s['h_box']))])
q='r32 %x 43; r32 %x 43'%(WORK,WORK+172); r=send(f,'wait 1500; mark a; %s; wait 8000; mark b; %s'%(q,q),30,8)
ldfile.load(f,[ldfile.words(0x985658,0x38e00000),ldfile.words(0x985580,0xf821ffc1)])
m=[int(x) for x in re.findall(r'mark [ab] n=(\d+)',r)]; L=[[int(x,16) for x in q[1].split()] for q in re.finditer(r'^[0-9a-f]{8}: (.*)$',r,re.M)]; k=m[1]-m[0]; print([len(x) for x in L],k)
for i,n in enumerate(('Kugel','Kasten')):
    d=[(y-x)/k for x,y in zip(L[i],L[2+i])]; print('%s: %.0f Aufrufe je Bild, %.2f Ebenen im Mittel, ausserhalb %.0f %%'%(n,d[0],d[1]/max(d[0],1e-9),100*d[2]/max(d[0],1e-9))); print('   Zahl der Ebenen:',' '.join('%d:%.0f'%(j,x) for j,x in enumerate(d[3:23]) if x>.5)); print('   Abbruch bei Ebene:',' '.join('%d:%.0f'%(j,x) for j,x in enumerate(d[23:43]) if x>.5))
f.quit()
