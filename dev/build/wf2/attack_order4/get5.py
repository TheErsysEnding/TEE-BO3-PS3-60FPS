"""get5.py: lit5 / skin5 / cull5 = my form (src/part/final/part.json) on top of the same build without figure lists; the culling program at d66000"""
import json,struct,hashlib
H='@BO3@/build/wf2/attack_order4/'; B=H+'bin/'; P=json.load(open(H+'src/part/final/part.json'))['parts']['figlists']['places']; C=0xd66000; r=lambda n: bytearray(open(B+n+'.bin','rb').read()); L,S=r('lit0'),r('skin0'); n=0
for a,old,new in P:
    a=int(a,16)
    for b,D in ((0xb81e80,L),(0xbde180,S)):
        if b<=a<b+len(D):
            assert D[a-b:a-b+4].hex()==old,(hex(a),D[a-b:a-b+4].hex(),old); n+=1
            if ' ' in new: assert new=='b cull_prog'; w=0x48000000|(C-a)&0x3fffffc
            else: w=int(new,16)
            struct.pack_into('>I',D,a-b,w)
c=open(H+'src/part/final/cull.bin','rb').read(); assert len(c)==0x3c00
for k,d in dict(lit5=L,skin5=S,cull5=c).items(): open(B+k+'.bin','wb').write(d); print(k,hashlib.sha1(d).hexdigest()[:12],end=' ')
A=json.load(open(B+'addr.json')); A['cull5']=C; json.dump(A,open(B+'addr.json','w')); print('words',n)
