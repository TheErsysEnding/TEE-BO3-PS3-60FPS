import sys; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/mesh'); from cmpmesh import *
m,D,Z,nw,end,c=run2(B[0],int(B[1])); C=collections.Counter(); 
for i,d in enumerate(D):
    G=dict(d[13])
    C[('n<64' if d[2]<64 else 'n>=64','%x'%d[9],'%x'%(d[14] or 0),'pos ok' if (d[4]&0x7fffffff)<0x9f00000 else 'POS %x'%d[4],'idx loc %x'%G.get(0x1820,0),'cull %x'%(d[6] or 0))]+=1
    if d[2]==3: print(i,'n 3 pos %x idx %x base %x prog %x'%(d[4],d[1],d[8],d[9]))
for k,v in C.most_common(40): print(v,*k)
for i,d in enumerate(D):
    if d[1]==0x3c540b0: print('draw',i,'n',d[2],'pos %x base %x prog %x fmt %x'%(d[4],d[8],d[9],d[14]),d[3][:6] if d[3] is not None else None)
