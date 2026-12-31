"""kept.py: the game's own use of the blocks kept from the job before: list 2 with a figure as first thing behind list 13 / 2 with the kept notes (as the game does it) against the same job with a freshly loaded program"""
import sys,re; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
O4='@BO3_WSL@/build/wf2/attack_order4/'; R='@BO3@/build/wf2/sim/near/v4/run/'; B='@BO3_WSL@/build/wf2/attack_models_b/lit2/run/'
for name in ('r20','fire'):
    for sc_,img in ((name+'_2',O4+'bin/lit5.bin'),(name+'_f',B+'lit_o.img')):
        for prev in (13,2):
            r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 250 ./../spe_n %s.txt lit 2 0 %s %s %sbin/ilists_d3ec80.bin@d3ec80 4 sw=0 vb=0 print=4 prev=%d fixn=5 capchk=0 2>&1'%(W(R),sc_,img,img,O4,prev)],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
            o=r.stdout; g=re.findall(r'(\d+) commands, end',o); print(name,sc_,'behind',prev,'kept against fresh:','WRONG' if 'other command' in o or r.returncode else 'the same list','commands',g[:1],[l.strip()[:200] for l in o.split('\n') if 'other command' in l or ' x ' in l][:4])
