"""predwhy.py "commands" ...: checking variant: which words conflict, how large the position differences are"""
import sys,struct; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import pred; from abw import *
fl=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
f=ftp()
for t in A:
    pred.clear(f); a=send(f,t.rstrip('; ')+'; where',40,6); w=pred.rd(f,(pred.WORK+pred.BASE,16),(pred.WORK+pred.BASE+72+768,401)); T={}; C={}
    for i in range(80):
        k,s,u,c,tm=w[1][1+5*i:6+5*i]
        if k>>31 and (k&0xffff): T.setdefault(tm,{})[k&0xffff]=(fl(s)-fl(u),fl(c)-fl(u)); C[k&0xffff]=C.get(k&0xffff,0)+1
    print('=====',t[:60]); pred.stat(f)
    print('  Protokoll:',C)
    for tm in sorted(T)[-6:]: print('   ',tm,{k:('%.3f'%v[0],'%.3f'%v[1]) for k,v in T[tm].items() if k in (48,52,56,60,64,68,188,192)})
f.quit()
