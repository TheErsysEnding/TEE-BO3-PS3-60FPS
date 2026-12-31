"""abpair.py "words A" "words B" [rounds] - direct comparison of two states, e.g. "code 3ebea8 f821fce1" "code 3ebea8 48..." """
import sys; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *
f=ftp(); abw(f,[('A',A[0]),('B',A[1])],int(A[2]) if len(A)>2 else 40); send(f,A[int(A[3]) if len(A)>3 else 1],20,2); f.quit()
