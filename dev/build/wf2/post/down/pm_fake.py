"""made-up console for 'downchk.py test': answers like the plugin, rows out of the recording frame2; state 2 changes 7 values by one"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post']; import pm, re, numpy as np
T='x/'; M=pm.M('frame2',None); S={'w':0,'d':b''}
class Q: quit=lambda s: None
ftp=lambda: Q()
def send(f,cmd,*a):
    o=''
    for c in [x.strip() for x in cmd.split(';')]:
        m=re.match(r'w32 2c9ea40 (\d)',c)
        if m: S['w']=int(m[1]); o+='w32 ok\n'
        m=re.match(r'snap (\w+) (\w+)',c)
        if m:
            b=np.frombuffer(M.rd(int(m[1],16),int(m[2],16)),np.uint8).copy()
            if S['w']==2: b[[101,505,909,2563,2567,7777,15001-2560+1200]]^=1
            S['d']=bytes(72)+b.tobytes(); o+='snap ok\n'
        if c.startswith('r32'): o+='02c9ea40: %08x 00000010 00000000 00000000 00000001 00000000 306411c0 c31dbc40\n'%S['w']
    return o
get=lambda f,n: S['d']
