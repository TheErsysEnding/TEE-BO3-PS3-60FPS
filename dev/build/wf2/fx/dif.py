from fxlib import *
B=blob_read('x/hf36s.blob'); P={fphash(p):p for h,p in B}
for x,y in (('eb9b80e3ef4f0535','e491d5443a3eb816'),('eb9b80e3ef4f0535','e0f8ebc85e51befd'),('d30355181b47fb0e','e0f8ebc85e51befd'),('d30355181b47fb0e','e491d5443a3eb816')):
    a=open(D+'fp/%s.fp'%x,'rb').read(); b=P[y]; print(x,y,len(a),len(b))
    for i in range(0,min(len(a),len(b)),16):
        if a[i:i+16]!=b[i:i+16]: print('  %x'%(i//16),a[i:i+16].hex(' ',4),'|',b[i:i+16].hex(' ',4))
