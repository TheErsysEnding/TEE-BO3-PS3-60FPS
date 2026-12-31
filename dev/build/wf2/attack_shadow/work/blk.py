import os,sys; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow'); import view as V
for b in (0x1997400,0x1a8ac80):
    print('block %x'%b); L=[]
    for o in range(0xca000,0xf3880,4):
        try: x=V.w(b+o)
        except Exception: continue
        if 0x30000000<=x<0x39f00000 or 0xc0000000<=x<0xcf900000: L.append((o,x))
    print(len(L),' '.join('%x:%x'%y for y in L[:120]))
