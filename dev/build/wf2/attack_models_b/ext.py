"""ext.py: job programs out of the ELF files -> img/<name>_<job>.bin ; lists words changed by the parts of all17.json in the three jobs and the hook words of the models part"""
import struct, json, sys
B='@BO3@/build/'
J={'depth':(0xbc8280,89856),'sm':(0xbb4a80,79856),'bsp':(0xba2500,75056),'lit':(0xb81e80,132704)}
class Elf:
    def __init__(s,p):
        s.f=open(p,'rb').read(); assert s.f[:4]==b'\x7fELF'; ph=struct.unpack_from('>Q',s.f,32)[0]; es,en=struct.unpack_from('>HH',s.f,54); s.S=[]
        for i in range(en):
            t,fl,o,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',s.f,ph+i*es)
            if t==1: s.S.append((va,fs,o,ms))
    def rd(s,a,n):
        for va,fs,o,ms in s.S:
            if va<=a and a+n<=va+fs: return s.f[o+a-va:o+a-va+n]
        raise KeyError(hex(a))
if __name__=='__main__':
    E={'orig':'@BO3@/input/EBOOT.elf','v19':B+'patch/zm_all10.elf','t33':B+'patch/zm_t33s.elf'}
    I={}
    for k,p in E.items():
        e=Elf(p); print(k,[(hex(a),hex(n)) for a,n,o,m in e.S])
        for j,(a,n) in J.items():
            d=e.rd(a,n); I[k,j]=d; open('img/%s_%s.bin'%(k,j),'wb').write(d)
    for j,(a,n) in J.items():
        for x,y in (('orig','v19'),('v19','t33')):
            D=[a+i for i in range(0,n,4) if I[x,j][i:i+4]!=I[y,j][i:i+4]]; R=[]
            for q in D:
                if R and q-R[-1][1]<=16: R[-1][1]=q
                else: R.append([q,q])
            print(j,x,'->',y,len(D),'words:',' '.join('%x-%x(img %x)'%(p,q,p-a) for p,q in R))
    d=json.load(open(B+'live/all17.json')); m=json.load(open(B+'wf2/models/part/final/part.json')); W={}
    for k,p in d['parts'].items():
        for w in p['places']: W[int(w[0],16)]=(k,w)
    e=Elf(E['t33'])
    for k,p in m['parts'].items():
        for w in p['places']:
            a=int(w[0],16); o=e.rd(a,4).hex()
            if a in W or o!=w[1]: print('CONFLICT',w,W.get(a),o)
    print('hook words',sum(len(p['places']) for p in m['parts'].values()))
