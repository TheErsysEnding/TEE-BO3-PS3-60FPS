"""teelog.py name [times] [pause s]: reads the log of a running match and the clock, changes nothing; prints only new lines"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; from ps3 import *; import subprocess
o='@BO3@/logs/tee/%s.txt'%A[0]; n=int(A[1]) if len(A)>1 else 1; last=-1
for k in range(n):
    if k: time.sleep(int(A[2]) if len(A)>2 else 60)
    f=ftp(); d=get(f,T+'tee_bo3_auto.txt'); f.quit(); m=re.search(r'GPU: (\d+) Mhz \| VRAM: (\d+)/\d+',web('/gpuclock.ps3',40)[1])
    old=open(o,'rb').read() if os.path.exists(o) else b''
    if d[:300]!=old[:300] or len(d)<len(old): print('neue Partie, altes Protokoll bleibt liegen') if old else None; o=o if not old else o[:-4]+time.strftime('_%H%M%S.txt')
    open(o,'wb').write(d); open('@BO3@/logs/tee/takt.txt','a',newline='\n').write('%s %s Zeile %d Takt %s/%s\n'%(time.strftime('%H:%M:%S'),o.split('/')[-1],d.count(b'\n'),m[1],m[2]))
    r=subprocess.run([sys.executable,'@BO3@/src/tee.py',o],capture_output=True,encoding='utf8').stdout.split('\n'); N=[z for z in r[1:] if z.strip() and int(z.split()[0])>last]
    if N: last=int(N[-1].split()[0])
    print(time.strftime('%H:%M:%S'),'Takt %s/%s'%(m[1],m[2]),'Protokoll bis %d s'%last); 
    if n>1 or k: print('\n'.join(N[-14:]))
