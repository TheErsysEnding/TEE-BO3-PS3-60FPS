"""dl.py from to : listing of r_draw_lit (file places; the program is loaded at 4000) with the exe address base b81e80"""
import sys,re
a,b=int(sys.argv[1],16),int(sys.argv[2],16); o=[]
for l in open('@BO3@/build/spe/r_draw_lit.txt',encoding='utf8',errors='replace'):
    m=re.match(r'\s*([0-9a-f]+):\s+(..) (..) (..) (..)\s+(\S+)\s*(.*)',l)
    if m and a<=int(m[1],16)<b: o.append('%s %s%s%s%s %s %s'%(m[1],m[2],m[3],m[4],m[5],m[6],re.sub(r'\s*#.*','',m[7]).replace('\t',' ')))
n=int(sys.argv[3]) if len(sys.argv)>3 else 4
for i in range(0,len(o),n): print(' | '.join('%-44s'%x for x in o[i:i+n]))
