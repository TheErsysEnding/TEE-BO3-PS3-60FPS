"""waitq.py text [n]: waits until logs/queue.log holds the end mark of the newest line whose command contains the text (reads only the log file on this PC), then prints that part of the log"""
import sys, time, re
P='@BO3@/logs/queue.log'; X=sys.argv[1]; T=time.time(); lim=float(sys.argv[2]) if len(sys.argv)>2 else 3300
while time.time()-T<lim:
    s=open(P,encoding='utf8',errors='replace').read()
    for m in reversed(list(re.finditer(r'^== (\d+) \S+ (.*)$',s,re.M))):
        if X in m.group(2):
            e=re.search(r'^(FERTIG|FEHLER|ABBRUCH) .*$',s[m.end():],re.M)
            if e: print(time.strftime('%H:%M:%S'),s[m.start():m.end()+e.end()][:14000]); sys.exit(0)
            break
    time.sleep(6)
print('nothing yet')
