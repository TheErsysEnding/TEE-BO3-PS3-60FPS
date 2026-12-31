"""live_img.py: the images take (new way to the next job) and kn (+ quiet polling) as one live part at dbb000 -> live/take.bin, live/kn.bin, live/kimg.S, live_img.json; prints the console commands"""
import mkimg, json, os
D='@BO3@/build/wf1/r2_server/pm/'; AT=0xdbb000; os.makedirs(D+'live',exist_ok=True); s=' .text\n'; a=AT; A={}
for n,k in (('take',False),('kn',True)):
    im,sy=mkimg.image2(k); open(D+'live/%s.bin'%n,'wb').write(im); s+=' .balign 128\n .globl im_%s\nim_%s: .incbin "%slive/%s.bin"\n'%(n,n,D,n); A[n]=(a,len(im)); a=a+len(im)+127&~127
open(D+'live/kimg.S','w',newline='\n').write(s+' .balign 128\n'); assert a<=0xdc3600; Z=max(z for _,z in A.values())
json.dump({'at':'%x'%AT,'work':'2c9e200','variants':{'0':[],'1':['kimg']},'parts':{'kimg':{'files':['build/wf1/r2_server/pm/live/kimg.S'],'places':[]}}},open(D+'live_img.json','w',newline='\n'),indent=1)
print('w32 e474b0 %x'%Z,'| base = w32 e474a4 b0a100 |',' | '.join('%s = w32 e474a4 %x'%(n,x) for n,(x,_) in A.items()),'| end %x'%a)
