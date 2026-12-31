"""statab.py rounds fire(0/1) [name=command,command ...]: version 18 in the full crowd (round 20): variants change every 1.5 s in the same scene. Without variants: search for changed statistics old / new"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from abw import *; import hold,give,crowd
R=int(ARG[0]); fire=ARG[1]=='1'; V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ')) for a in ARG[2:]] or [('alt','code 5ee854 7f632e70'),('neu','code 5ee854 487d981c')]
f=ftp(); g=give.load(f,'minigun') if fire else 0; W=[(n,crowd.HOME+'; '+w) for n,w in V]; send(f,crowd.prep(9)+('scall %x; wait 900; %s'%(g,hold.cmd(f,0x800)) if fire else 'wait 100'),40,1,9.5)
try: abw(f,W,R,1500,250)
finally: print(send(f,hold.cmd(f,0)+'; '+V[-1][1]+'; where',15,1.5).strip()[-150:-30]); f.quit()
