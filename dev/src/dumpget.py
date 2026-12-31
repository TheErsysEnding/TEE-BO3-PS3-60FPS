"""dg(f, addr, size) -> bytes of the running game, read in one piece"""
import sys,time; sys.path.insert(0,'@BO3@/src')
from remote import send; from ps3 import get,T
def dg(f,a,n): send(f,'dump %x %x'%(a,n),30,2); time.sleep(.3); d=get(f,T+'tee_dump.bin'); assert len(d)==n,(len(d),n); return d
