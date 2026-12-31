"""startloop.py times [seconds in the match]: starts the game again and again (local match with zombies, invulnerable player on the fixed spot), checks that level time and pictures go on, quits.
Stops at once when the game does not answer any more, shows with hang.py where it stands and leaves it like that."""
import sys,time,re,subprocess; sys.path.insert(0,'@BO3@/src'); C=sys.argv[1:]; sys.argv=['x']
from ps3 import *; from remote import send; import autorun
say=autorun.say; n=int(C[0]); sec=int(C[1]) if len(C)>1 else 60; good=0
for i in range(n):
    r=subprocess.run([sys.executable,'@BO3@/src/autorun.py','start','1'],capture_output=True,text=True,encoding='utf8'); out=r.stdout.strip()
    if r.returncode: say('Start %d Ende %d'%(i+1,r.returncode),out[-300:]); (r.returncode==2) and print(subprocess.run([sys.executable,'@BO3@/src/hang.py','200'],capture_output=True,text=True,encoding='utf8').stdout[:9000]); break
    f=ftp(); L=[]; T0=time.time()
    while time.time()-T0<sec:
        a=send(f,'where; mark a; wait 3000; mark b; where',12,1,3); q=[int(x) for x in re.findall(r'leveltime (\d+)',a)]; m=[(int(x),int(y)) for x,y in re.findall(r'mark [ab] n=(\d+) t=(\d+)',a)]
        if a.startswith('KEINE ANTWORT') or len(q)<2 or q[1]<=q[0]: L=None; break
        L.append((m[1][0]-m[0][0])*1000/(m[1][1]-m[0][1])); time.sleep(4)
    f.quit()
    if L is None: say('Start %d: das Spiel steht'%(i+1)); print(subprocess.run([sys.executable,'@BO3@/src/hang.py','200'],capture_output=True,text=True,encoding='utf8').stdout[:9000]); break
    good+=1; say('Start %d gut, Levelzeit %d ms, FPS %s'%(i+1,q[1],' '.join('%.0f'%x for x in L))); autorun.leave(); time.sleep(6)
say('%d von %d Starts ohne Haenger'%(good,n)); sys.exit(good!=n)
