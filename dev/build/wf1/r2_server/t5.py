"""t5.py snap: model cost of steps, own time by our parts and by functions, frames 0 and 1 and commands"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv
snap=sys.argv[1]; m=sv.mk(snap); m.costs('game'); m.option('mode',2); m.option('coldcache'); MS=3192e3; G=collections.Counter(); GI=collections.Counter(); GN=collections.Counter()
for n,r in cmpsv.steps(m,snap):
    if not n.startswith('server frame'): m.clearprofile(); continue
    F=m.profile().functions(); m.clearprofile()
    for x in F:
        nm=m.name(x[0]); k=nm.split()[1] if ' ' in nm else nm; k=k.split(':')[0] if ':' in k else '%x'%x[0]; G[k]+=x[2]/MS; GI[k]+=x[1]; GN[k]+=x[4]
T=sum(G.values()); print('both frames %.3f ms'%T)
for k,v in G.most_common(int(sys.argv[2]) if len(sys.argv)>2 else 90): print('%8.3f ms %5.1f %% %9d instr %7d calls %s'%(v,100*v/T,GI[k],GN[k],k))
