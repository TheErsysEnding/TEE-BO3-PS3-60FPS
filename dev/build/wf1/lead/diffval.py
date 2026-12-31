import sys; sys.argv=['x']+sys.argv[1:]
src=open('@BO3@/build/wf1/lead/allpic.py',encoding='utf8').read(); AD=[int(x,16) for x in sys.argv[4].split(',')]; n=int(sys.argv[5]); k=sys.argv[3]; who=sys.argv[6]
sys.argv=['x',sys.argv[1],sys.argv[2],who]; exec(src.split('bad = 0')[0])
a=machine1(who,'0'); ra=run(a,who); b=machine1(who,k); rb=run(b,who)
for x in AD:
    o=machine1(who,'0'); print('%x'%x,'start',o.read(x,n).hex(' ',4)); print('     old  ',a.read(x,n).hex(' ',4)); print('     new  ',b.read(x,n).hex(' ',4))
