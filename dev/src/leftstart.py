"""after a restart of the console: moves the XMB cursor from PlayStation Network to the disc icon (two times left) and checks the picture"""
import sys,time; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from ps3 import *; import autorun
xmbshot('auto_xmb'); c=lambda: autorun.like('auto_xmb.png','xmb_start.png',(205,205,365,300))
if c()<.9:
    for i in range(2): web('/pad.ps3?left'); time.sleep(2); web('/pad.ps3?off'); time.sleep(3)
    xmbshot('auto_xmb')
print('Disc-Symbol passt zu %.2f'%c()); sys.exit(c()<.9)
