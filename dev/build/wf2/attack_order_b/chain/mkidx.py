"""mkidx.py new_frame2.pkl out.bin: index lists of tdraw.py for the simulator's option -idx (steps 14 and 15)"""
import sys,pickle,struct,numpy as np
K=pickle.load(open(sys.argv[1],'rb')); f=open(sys.argv[2],'wb'); n=0
for (st,no),t in sorted(K.items()): t=np.asarray(t,'<u4').reshape(-1); f.write(struct.pack('<3I',st,no,len(t))+t.tobytes()); n+=len(t)
print(len(K),'lists',n//3,'triangles')
