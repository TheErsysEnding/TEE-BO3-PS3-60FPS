"""helpers for polygons in the map (convex hull, cut)"""
import numpy as np
def hull(P):
    P=sorted(map(tuple,P)); 
    def half(P):
        h=[]
        for p in P:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h
    a,b=half(P),half(P[::-1]); return np.array(a[:-1]+b[:-1])
def cut(P,a,b,c):
    O=[]
    for i in range(len(P)):
        p,q=P[i],P[(i+1)%len(P)]; d,e=a*p[0]+b*p[1]+c,a*q[0]+b*q[1]+c
        if d>=0: O.append(p)
        if (d>=0)!=(e>=0): t=d/(d-e); O.append(p+(q-p)*t)
    return np.array(O)
