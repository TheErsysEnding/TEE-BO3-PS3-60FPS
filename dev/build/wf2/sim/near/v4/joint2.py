"""joint2.py [runs]: like joint.py, but with spe_n (my copy with the switch fixn = the two notes set back behind the job before) and lists 2 and 13 behind each other in both orders; figures' (lit5) against figures' + models' lists (litall)"""
import sys,re; A=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
O4='@BO3_WSL@/build/wf2/attack_order4/'; R='@BO3@/build/wf2/sim/near/v4/run/'; N=A[0] if A else '6'
for name in ('r20','fire'):
    for mode in (0,1,2):
        for lst,prev in ((2,13),(2,2),(13,2)):
            for fix in ((0,3) if (mode==2 and lst==2) else (3,)):
                r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 250 ./../spe_n %s_%d.txt lit %d 0 %sbin/lit5.bin %sbin/litall.bin %sbin/ilists_d3ec80.bin@d3ec80 %s sw=0x3d vb=1 print=3 prev=%d fixn=%d 2>&1'%(W(R),name,mode,lst,O4,O4,O4,N,prev,fix)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
                o=r.stdout; w=re.search(r'with filter .*?draws (\d+).*?triangles (\d+) -> (\d+)',o); E=[re.sub(r';.*','',l).strip() for l in o.split('\n') if ' x ' in l and 'outside of own' not in l]
                print('%-4s near %d list %2d behind %2d, notes %s: %s, draws %s, triangles %s -> %s; %s'%(name,mode,lst,prev,'set back' if fix else 'kept    ','WRONG' if 'other command' in o or r.returncode else 'right',w and w[1],w and w[2],w and w[3],' | '.join(E)))
