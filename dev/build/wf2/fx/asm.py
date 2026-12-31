"""asm.py: text assembler for pixel programs in the notation of fpdis.py / tshow.py:
   OP[_x2|_d2..][_sat][.X|.H][ CC] dst, a, b, c [texN] [(NE.wwww)]      dst '-' = none
   sources: R1.xyz -H2.w |R3| f[TEX0].zwzz {1, 2, 3, 4}.x  c3.zz (= number 3 the draw supplies)
asm(text) -> (program bytes, {number: [places in quads]}); comments behind ;"""
import re, sys, struct
sys.path.insert(0,'@BO3@/src')
from fpasm import ins, prog, swp
from fpdis import IN
SC={'_x2':1,'_x4':2,'_x8':3,'_d2':5,'_d4':6,'_d8':7}
def one(l):
    m=re.match(r'\s*([A-Z0-9]+)((?:_x2|_x4|_x8|_d2|_d4|_d8)?)(_sat)?(?:\.(X|H))?( CC)?\s+(.*)$',l); assert m,l
    op,sc,sat,pr,cc,rest=m.groups(); cond=('TR','xyzw'); k=re.search(r'\((LT|EQ|LE|GT|NE|GE|FL)\.([xyzw]+)\)\s*$',rest)
    if k: c=k.group(2); cond=(k.group(1),c*4 if len(c)==1 else c); rest=rest[:k.start()].rstrip()
    t=0; k=re.search(r'\s+tex(\d+)\s*$',rest)
    if k: t=int(k.group(1)); rest=rest[:k.start()]
    A=[]; d=0; s=''
    for ch in rest:
        if ch=='{': d+=1
        if ch=='}': d-=1
        if ch==',' and not d: A.append(s.strip()); s=''
        else: s+=ch
    if s.strip(): A.append(s.strip())
    no=A[0][0]=='-'; dst='R63'+A[0][1:] if no else A[0]; S=[]; num=None
    for a in A[1:]:
        sg='-' if a[0]=='-' else ''; a=a.lstrip('-'); ab='|' if a[0]=='|' else ''; a=a.strip('|')
        if a[0]=='{': n,_,w=a[1:].partition('}'); S.append((sg+ab+(w or '.xyzw')+ab,tuple(float(x) for x in n.split(',')))); continue
        if re.match(r'c\d',a): r,_,w=a.partition('.'); num=int(r[1:]); S.append((sg+ab+'.'+(w or 'xyzw')+ab,('P',num))); continue
        a=re.sub(r'f\[(\w+)\]',r'\1',a); S.append(sg+ab+a+ab)
    S=[(s[0],(0.,0.,0.,0.)) if isinstance(s,tuple) and s[1][:1]==('P',) else s for s in S]
    i=ins(op,dst,*S,p={'X':1,'H':2,None:0}[pr],sat=1 if sat else 0,sc=SC.get(sc,0),tex=t,cc=1 if cc else 0,no=1 if no else 0,cond=cond)
    if not any(isinstance(x,str) and re.match(r'-?\|?(TEX|COL|WPOS|SSA|FOGC)',x) for x in S): i[0][3]&=~0x3fe00000      # as the game's programs: these bits only stand where an interpolated input is read
    if no: i[0][0]&=~0x80
    return i,num
def asm(text):
    L=[]; con={}; q=0
    for l in text.split('\n'):
        l=l.split(';')[0].strip()
        if not l: continue
        i,num=one(l)
        if num is not None: assert i[1] is not None; con.setdefault(num,[]).append(q+1)
        q+=2 if i[1] is not None else 1; L.append(i)
    return prog(L),con
if __name__=='__main__':
    from fxlib import *
    import fpdis
    T=templates(); bad=0
    for n,t in T.items():
        O,K,R=fpdis.dec(t.prog,3000); txt=[l[4:] for l in O]; pl={p:c for c,d,P in t.con for p in P}; lines=[]; 
        for l,o in zip(txt,O):
            q=int(o[:3],16)
            if ' -, ' in l: w=struct.unpack_from('>4I',t.prog,16*q)[0]; w=swp(w); l=l.replace(' -, ',' -.'+''.join('xyzw'[i] for i in range(4) if w>>9+i&1)+', ') if w>>9&15 not in (0,15) else l
            if q+1 in pl: l=re.sub(r'\{[^}]*\}','c%d'%pl[q+1],l)
            lines.append(l)
        b,c=asm('\n'.join(lines)); a=t.prog; same=b==a; d=[i for i in range(0,min(len(a),len(b)),16) if a[i:i+16]!=b[i:i+16]]; bad+=not same
        print(n,'same' if same else 'differs at %d places of %d'%(len(d),len(a)//16),{k:v for k,v in c.items()}=={c_:P for c_,_,P in t.con})
        for i in d[:6]: print('   %x'%(i//16),a[i:i+16].hex(' ',4),'|',b[i:i+16].hex(' ',4),'|',next(l for l in O if int(l[:3],16)<=i//16 and int(l[:3],16)>=i//16-1))
