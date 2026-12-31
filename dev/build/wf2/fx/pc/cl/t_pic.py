"""t_pic.py: recorded pictures frame2 / frame3 in the simulator: run A = the game's lists, run B = the lists that the machine code of cloud.c makes for the same clouds; all picture memories after every step"""
import sys; sys.argv=['x','0']; sys.path[:0]=['@BO3@/build/wf2/fx/pc/cl','@BO3@/build/wf2/fx/pc/sim']
from t_cloud import *; from lists import rain, write, sim, SIM
for f in ('frame2','frame3'):
    mm,O=rain(f); setpos(mm.b(0x30000000+(O[0][2].off[0]&0x7fffffff),6144)); Q=[]
    for s,k,d,C,pos,ix in O:
        setup(C,eye=(856.,-5330.,127.)); call(); g=drops(); Q.append((s,k,len(ix),(4*g[:,None]+np.array([0,1,2,2,1,3])).ravel()))
    write(SIM+'pic.lst',Q); t=sim(f,'pic.lst','-each'); print(f,'drops per draw',[len(q[3])//6 for q in Q],[l[:200] for l in t.split('\n') if 'RESULT' in l or 'lists' in l or 'OUTPUT' in l])
    bad=[(s,k,n,ix[6:]) if j==1 else (s,k,n,ix) for j,(s,k,n,ix) in enumerate(Q)]; vis=[visible(O[j][3],(2*np.frombuffer(mm.b(0x30000000+(O[0][2].off[0]&0x7fffffff),6144),'>i2').reshape(-1,3).astype(float)+1)/65535) for j in range(len(Q))]
    q=[(s,k,n,ix.reshape(-1,6)[~np.isin(ix.reshape(-1,6)[:,0]//4,np.nonzero(vis[j])[0][:3])].ravel()) for j,(s,k,n,ix) in enumerate(Q)]; write(SIM+'pic.lst',q); t=sim(f,'pic.lst'); print('   counter check, 3 visible drops per cloud taken out:',[l[:200] for l in t.split('\n') if 'RESULT' in l])
