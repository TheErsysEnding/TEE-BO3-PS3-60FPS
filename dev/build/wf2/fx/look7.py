import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/'
P=np.load(D+'shots/a_4.npy',mmap_mode='r').astype(int)
s=np.array(Image.open(D+'shots/s_alt.png').convert('RGB')).astype(int); sn=np.array(Image.open(D+'shots/s_neu.png').convert('RGB')).astype(int)
F0,N,O,F1=[P[i][:,:,1:4] for i in range(4)]
g=lambda m,y,x,k=4:m[y:y+k,x:x+k].mean()
print('alpha channel free/new/old at chimney',P[0][150,350],P[1][150,350],P[2][150,350],P[3][150,350])
for y in range(84,232,8):
    print(y,'free0',' '.join('%3d'%g(F0,y,x) for x in range(322,390,6)),'| free1',' '.join('%3d'%g(F1,y,x) for x in range(322,390,6)),'| old',' '.join('%3d'%g(O,y,x) for x in range(322,390,6)),'| new',' '.join('%3d'%g(N,y,x) for x in range(322,390,6)))
