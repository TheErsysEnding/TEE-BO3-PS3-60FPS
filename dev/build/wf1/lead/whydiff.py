import sys; Q=sys.argv[1:]; src=open('@BO3@/build/wf1/lead/allpic.py',encoding='utf8').read(); sys.argv=['x',Q[0],Q[1],'main']; exec(src.split('bad = 0')[0])
import collections
a=machine1('main','0'); a.option('mode',1); r=run(a,'main'); p=a.profile(); print(r.n); f=p.functions() if hasattr(p,'functions') else p.fns
try: p.show(16,'fn')
except Exception as e: print(e)
