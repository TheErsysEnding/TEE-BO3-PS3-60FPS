"""refresh.py: takes the job programs out of my complete test build, compares them with the translated ones and translates + compiles what is new"""
import struct,json,os,subprocess
W='@BO3@/build/wf2/attack_order_b/'; T=W+'patchtest/'; Q='@BO3@/build/wf2/order/patchtest/'
d=open(T+'out.elf','rb').read(); n=struct.unpack_from('>H',d,56)[0]; ph=struct.unpack_from('>Q',d,32)[0]; S=[struct.unpack_from('>2I6Q',d,ph+56*i) for i in range(n)]
def a(ad,k):
    for t,fl,o,v,p_,fs,ms,al in S:
        if t==1 and v<=ad<v+fs: return d[o+ad-v:o+ad-v+k]
q=json.load(open(T+'out.parts.json')); prog=int(q['figlists_figlists']['sym']['cull_prog'],16)
open(T+'skfin.bin','wb').write(a(0xbde180,12608)); open(T+'cull.bin','wb').write(a(prog,0x3c00)); lit=a(0xb81e80,132704); open(T+'litf.bin','wb').write(lit); old=open(Q+'litf.bin','rb').read(); print('drawing job of my build the same as the one order translated:',lit==old,len(lit),len(old),'different words',sum(lit[i:i+4]!=old[i:i+4] for i in range(0,min(len(lit),len(old)),4)))
print('words 160640..: place of the culling program in the job',[hex(x) for x in struct.unpack('>4I',a(0xbde180+0x2390,16))])
def tr(n,*f): print(subprocess.run(['python',W+'chain/sim/spusim.py',W+'chain/sim/%s.c'%n,*f],capture_output=True,text=True).stdout.strip()[-60:]); r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/attack_order_b/chain/sim/mk.sh',n],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); print(n,r.stdout.strip()[-60:],r.stderr[-300:])
tr('skfin',T+'skfin.bin@4000',T+'cull.bin@1d000')
