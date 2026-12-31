"""where do the pictures differ? largest places"""
import sys, numpy as np; rec=sys.argv[1]; F='s36_00f80000_960x720_cA.raw'; a,b=(np.fromfile('sim/%s_%s/%s'%(x,rec,F),'u1').reshape(720,960,4).astype(int) for x in 'ab'); d=abs(a-b).max(2)
B=d[:720,:960].reshape(18,40,24,40).sum((1,3)); print((B/1600).round(1)); ys,xs=np.nonzero(d>5); print(len(ys)); print([(int(x),int(y),a[y,x].tolist(),b[y,x].tolist()) for y,x in list(zip(ys,xs))[:6]])
