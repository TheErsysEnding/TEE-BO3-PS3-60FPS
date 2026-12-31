"""Comparison in the fixed scene (same place, full crowd of endless zombies):  crab.py rounds fire(0/1) variant ...    variant = parts of version 17 (room+srv) or name=command,command ; the base (version 16) is added, or  basis=command,command ;  @room+srv in a command list = these parts on, the others off, @ alone = all off"""
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import hold,give,crowd,new17
R=int(A[0]); fire=A[1]!='0'; B,H=new17.make(); used=set(re.findall(r'[a-z]+',' '.join(a.split('=',1)[-1] for a in A[2:]))); HA=H; H={g:v for g,v in H.items() if g in used} or H; ex=lambda t:re.sub(r'@([a-z0-9+]*)',lambda m:new17.words(H,m[1].split('+')),t.replace(',','; ')); base=new17.words(H,()) if not any(a.startswith('basis=') for a in A) else [a for a in A if a.startswith('basis=')][0][6:]; base=ex(base); A=[a for a in A if not a.startswith('basis=')]; V=[('Version 16',base)]+[(a.split('=')[0],ex(a.split('=',1)[1])) if '=' in a else (a,new17.words(H,a.split('+'))) for a in A[2:]]
f=ftp(); g=give.load(f,'minigun') if fire else 0; V=[(n,crowd.HOME+'; '+w) for n,w in V]; send(f,crowd.prep(9)+('scall %x; wait 900; %s'%(g,hold.cmd(f,0x800)) if fire else 'wait 100'),40,1,9.5)
try: abw(f,V,R,1500,250)
finally: print(send(f,hold.cmd(f,0)+'; '+new17.words(HA,())+'; '+base+'; where',15,1.5).strip()[-150:-30]); f.quit()
