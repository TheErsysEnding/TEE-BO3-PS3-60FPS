"""cfg.py: writes the configs for a test in the running game (live_<name>.json) and part.json (for the fixed build).   python cfg.py"""
import sys, json; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import mk
import shutil
D='build/wf1/r2_server/final/'
def oldp(L): return [['%x'%int(a,16),'%08x'%mk.oldword(int(a,16)),w] for a,w in L]
DEFS={'ik':dict(at='d3ed00',size=0,defs={},zero=0),'link':dict(at='d40000',defs={},zero=0),'occ':dict(at='d40600',defs={},zero=0),'pose2':dict(at='d3ee00',defs={'WORK':'work+0'},zero=128+16*4*132)}
def cfg(names,at,work,variants,live=True):
    P={}
    for n in names:
        shutil.copyfile(mk.gen(n,['-DSETS=16u'] if n=='pose2' else ()),'@BO3@/build/wf1/r2_server/final/%s.S'%n); q=DEFS[n]; P[n]={'files':[D+n+'.S'],'defs':q['defs'],'places':oldp(mk.LIVE[n] if live and n in mk.LIVE else mk.PL[n])}
        if q['zero']: P[n]['zero']=q['zero']
    return {'at':at,'work':work,'parts':P,'variants':variants}
def save(f,J): open('@BO3@/build/wf1/r2_server/'+f,'w',encoding='utf8',newline='\n').write(json.dumps(J,indent=1)+'\n')
if __name__=='__main__':
    save('live_pose2.json',cfg(['ik','pose2'],'d3ed00','2c9b900',{'0':[],'1':['ik'],'2':['ik','pose2']}))
    save('live_link.json',cfg(['link'],'d40000','2c9b900',{'0':[],'1':['link']}))
    save('live_occ.json',cfg(['occ'],'d40600','2c9b900',{'0':[],'1':['occ']}))
