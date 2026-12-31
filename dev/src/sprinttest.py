import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *
W=int(A[0],16); f=ftp()
for i in range(5):
    for off in ((1,0),(0,1))[i%2]:
        a=send(f,'w32 %x %d; tp 857 -5331 128 0 0; wait 4000; where; pad 200 0 128 0 128 128; pad 1800 4 128 0 128 128; wait 100; where; wait 500; where'%(W,off),30,6); P=re.findall(r'pos (-?\d+) (-?\d+) (-?\d+)',a)
        print('Original' if off else 'neu     ',P)
send(f,'w32 %x 0'%W,10,1); f.quit()
