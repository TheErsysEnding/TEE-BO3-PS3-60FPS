import re
s=open('@BO3@/build/wf2/shadow/edge.py').read()
s=s.replace("U=np.flatnonzero(need>=9)","U=np.flatnonzero((need>=9)|(need>.0004))").replace("for r in res[:14]: print('     ',r)","for r in res:\n        if r[0]<9 and r[0]>.0002: print('     ',r)")
s=s.replace("for k in (0,1):","for k in (1,):")
exec(compile(s,'edge2','exec'))
