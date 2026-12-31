import sys,struct; sys.path.insert(0,'@BO3@/build/wf2/order'); import snap,numpy as np
m=snap.S('r20'); c=0x38f3ab80; m.dump(c,24); n,o,s,b=struct.unpack_from('>4H',m.d,m.off(c+44)); print('surfaces',n,'size',s,'bones',b); d=m.arr(m.u(c+4)-64,8*(b+6),'>f4').reshape(-1,8)
np.set_printoptions(precision=3,suppress=True,linewidth=160); print(d[:12]); print(d[-10:]); print('entries'); m.dump(m.u(c),9*n if n<8 else 40,9)
