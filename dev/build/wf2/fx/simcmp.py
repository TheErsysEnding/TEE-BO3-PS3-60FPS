"""simcmp.py 2 3 [-m]: whole picture with the new effect programs against the old ones (simulator)  -m = without the marks"""
from fxlib import *; import cmp1, fxgen
def blobs(k,name='x/sim',marks=True,only=None,**kw):
    I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); MK=json.load(open(D+'x/mk%d.json'%k))['marks']; G=collections.defaultdict(dict); o=[]; n=[]
    for h,(t,v) in I.items():
        if t in fxgen.ROLE and (not only or h in only): m=MK.get(h,[0,0]); m=(1 if 'k' not in fxgen.ROLE[t] else m[0],m[1]) if marks else (0,0); G[m][h]=(t,v)
    for m,ids in G.items():
        N=cmp1.news(ids,m,**kw)
        for h,p in N.items(): b=open(D+'fp%d/%s.fp'%(k,h),'rb').read(); o.append((b,8<<24|0x400,0)); n.append((p,8<<24|0x400,0))
    blob_write(name+'0.blob',o); blob_write(name+'1.blob',n); return len(o)
def run(k,name='x/sim',opt=()):
    env=dict(os.environ,MSYS_NO_PATHCONV='1'); r=subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/fx/run.sh','../../../logs/snap/frame%d/frame.cmd'%k,'-t','4','-fpblob',name+'0.blob',name+'1.blob',*opt],stdin=subprocess.DEVNULL,capture_output=True,env=env); return r.stdout.decode('utf8','replace')+r.stderr.decode('utf8','replace')
if __name__=='__main__':
    A=sys.argv[1:]
    for k in (2,3):
        if str(k) in A: print('frame',k,blobs(k,marks='-m' not in A),'programs'); print(run(k))
