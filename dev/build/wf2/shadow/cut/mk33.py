"""mk33.py elf: takes the program r_draw_depth out of a finished build: base33.bin = without the words of my part, base33j.bin = the same with the three join words"""
import struct, json, sys
E=open(sys.argv[1],'rb').read(); S=[struct.unpack_from('>2I6Q',E,struct.unpack_from('>Q',E,32)[0]+56*i) for i in range(struct.unpack_from('>H',E,56)[0])]; A0=0xbc8280
o=next(o+A0-v for t,fl,o,v,p,fs,ms,al in S if t==1 and v<=A0<v+fs); old=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); d=bytearray(E[o:o+len(old)])
P=json.load(open('@BO3@/build/wf2/shadow/cut/part/final/part.json')); W=[]
def walk(x):
    if isinstance(x,list) and len(x)==3 and all(isinstance(y,str) for y in x): W.append(x)
    elif isinstance(x,list): [walk(y) for y in x]
    elif isinstance(x,dict): [walk(y) for y in x.values()]
walk(P); n=0
for a,ow,nw in W:
    x=int(a,16)-A0
    if 0<=x<len(d): struct.pack_into('>I',d,x,int(ow,16)); n+=1
print(n,'words of my part taken out; other words changed:',sum(d[i:i+4]!=old[i:i+4] for i in range(0,len(old),4))); H='@BO3@/build/wf2/shadow/cut/'; open(H+'base33.bin','wb').write(d)
for a,ow,nw in (['bc9ea4','7c000d0b','0f3cb18b'],['bc9eac','0922c596','0822cd16'],['bc9ed4','0838078a','0823c78a']):
    x=int(a,16)-A0; assert d[x:x+4].hex()==ow,(a,d[x:x+4].hex(),ow); struct.pack_into('>I',d,x,int(nw,16))
open(H+'base33j.bin','wb').write(d)
