"""finds in the snapshot r20: frame data, the view structures and the arguments of the depth job
used by depthsim (offline run of the SPE job r_draw_depth on real data)"""
import json, numpy as np, struct
import os; D='@BO3@/logs/snap/%s/'%os.environ.get('SNAP','r20')
j=json.load(open(D+'snap.json')); mm=np.memmap(D+'mem.bin',np.uint8,'r')
REG=[(int(a,16),l,o) for a,l,f,o in j['regions']]
def rd(a,n):
    for b,l,o in REG:
        if b<=a<b+l: return bytes(mm[o+a-b:o+a-b+n])
    raise KeyError(hex(a))
w=lambda a: struct.unpack('>I',rd(a,4))[0]
def find(v,lim=20):
    R=[]
    for b,l,o in REG[:4]:
        q=np.frombuffer(mm,'>u4',l//4,o) if o%4==0 else None
        for i in np.flatnonzero(q==v)[:lim]: R.append(b+4*int(i))
    return R
if __name__=='__main__':
    fb=w(0xe0be58); print('frame data',hex(fb),'common',[hex(w(0x2552200+4*i)) for i in range(4)],'desc',[hex(w(0xe0cdf0+4*i)) for i in range(8)])
    P=[a for a in find(fb,200)]; print(len(P),[hex(a) for a in P[:40]])
    for a in P:
        p=a-4200
        for q in find(p):
            v=q-1908
            try: print('p',hex(p),'view',hex(v),'index',w(v+388),'lists',hex(w(v+1904)))
            except KeyError: pass
