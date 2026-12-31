import sys; Q=sys.argv[1:]; src=open('@BO3@/build/wf1/lead/allelf.py',encoding='utf8').read(); sys.argv=['x',Q[0],Q[1],Q[2]]; exec(src.split("exec('def machine1' + tail)")[0]); exec('def machine1'+tail.split('bad = 0')[0])
b=machine1(Q[2],'1'); r=run(b,Q[2]); print(b.where(r)[:1500]); print([ '%x'%(x&0xffffffff) for x in b.regs.r[:32]])
