import re,sys
L=open('@BO3@/build/wf2/attack_order4/run/'+(__import__('os').environ.get('DIS','lit5'))+'.dis',encoding='utf8',errors='replace').read().split('\n'); a,b=int(sys.argv[1],16),int(sys.argv[2],16)
for l in L:
    m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(.*)',l)
    if m and a<=int(m[1],16)<b: print('%5s %s %s'%(m[1],m[2].replace(' ',''),re.sub(r'\s+',' ',m[3])))
