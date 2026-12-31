import sys, struct; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/src')
from vpdis import dec
import glob
for h in A:
    f=(glob.glob('vpd/%s*'%h)+glob.glob('vp3/%s*'%h))[0]; b=open(f,'rb').read(); print('==',f,len(b)//16)
    for i in range(len(b)//16): t,e=dec(struct.unpack_from('>4I',b,16*i)); print('%3d %s%s'%(i,t,'  END' if e else ''))
