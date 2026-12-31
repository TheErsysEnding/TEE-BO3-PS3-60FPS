import sys; Q=sys.argv[1:]; A=Q; src=open('@BO3@/build/wf1/lead/allpic.py',encoding='utf8').read(); sys.argv=['x',A[0],A[1],A[3]]; exec(src.split('bad = 0')[0])
a=machine1(Q[3],'0'); run(a,Q[3]); b=machine1(Q[3],Q[2]); run(b,Q[3])
for x,y in zip(a.seen2,b.seen2): print('  ' if x[:2]==y[:2] else '!!',x,'|',y if x!=y else 'same')
