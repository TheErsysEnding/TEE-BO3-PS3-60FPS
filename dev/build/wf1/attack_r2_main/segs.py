import pickle, collections, sys
SEG,sp=pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/out/seg_fire_41e8c0.pkl','rb'))
print(len(SEG),collections.Counter((p,n) for p,n,r,w in SEG)); print(type(SEG[0][2]), SEG[0][2][:3] if SEG[0][2] else '', 'sp',hex(sp))
def norm(L):
    o=[]
    for x in L:
        a,b=(x[0],x[1]) if not isinstance(x[1],(bytes,bytearray)) else (x[0],len(x[1]))
        o.append((a,b))
    return o
print(norm(SEG[0][2])[:5], norm(SEG[0][3])[:5])
