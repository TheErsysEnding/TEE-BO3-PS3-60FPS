"""cells -> rectangles -> triangles without T junctions; price in groups of 2x2 pixels"""
import numpy as np, math
def rects(K):
    """rows of kept cells -> rectangles [x0,x1,y0,y1): equal runs below each other are joined"""
    H=len(K); G=len(K[0]); R=[]; op={}
    for y in range(H+1):
        run=set()
        if y<H:
            x=0
            while x<G:
                if K[y][x]:
                    a=x
                    while x<G and K[y][x]: x+=1
                    run.add((a,x))
                else: x+=1
        for r in list(op):
            if r not in run: R.append((r[0],r[1],op.pop(r),y))
        for r in run:
            if r not in op: op[r]=y
    return R
def tris(R):
    """triangles over lattice points; every edge between two rectangles carries the corners of both"""
    top={}; bot={}                                       # corner x of the rectangles that begin / end at line y
    for x0,x1,y0,y1 in R: top.setdefault(y0,set()).update((x0,x1)); bot.setdefault(y1,set()).update((x0,x1))
    T=[]
    for x0,x1,y0,y1 in R:
        a=sorted({x0,x1}|{x for x in bot.get(y0,()) if x0<x<x1 and any(r[3]==y0 and r[0]<=x<=r[1] for r in R)}); b=sorted({x0,x1}|{x for x in top.get(y1,()) if x0<x<x1})
        i=j=0
        while i<len(a)-1 or j<len(b)-1:
            if j==len(b)-1 or i<len(a)-1 and a[i+1]<=b[j+1]: T.append(((a[i],y0),(b[j],y1),(a[i+1],y0))); i+=1
            else: T.append(((a[i],y0),(b[j],y1),(b[j+1],y1))); j+=1
    return T
def quads(T,ax,ay,bx,by):
    """expected number of 2x2 groups: a = step of one cell in x on the screen, b in y"""
    q=0.
    for (x0,y0),(x1,y1),(x2,y2) in T:
        ux,uy=(x1-x0)*ax+(y1-y0)*bx,(x1-x0)*ay+(y1-y0)*by; vx,vy=(x2-x0)*ax+(y2-y0)*bx,(x2-x0)*ay+(y2-y0)*by; A=abs(ux*vy-uy*vx)/2; P=math.hypot(ux,uy)+math.hypot(vx,vy)+math.hypot(ux-vx,uy-vy); q+=A/4+P/(2*math.pi)+.25
    return q
def fill(K,lim=3):
    """closes empty cells with at least lim kept neighbours (4 sides)"""
    K=K.copy()
    while 1:
        P=np.pad(K,1); n=P[:-2,1:-1].astype(int)+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:]; N=K|(n>=lim)
        if (N==K).all(): return K
        K=N
