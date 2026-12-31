"""refs.py from to [image]: every reference of r_draw_depth into an area of the image (absolute and relative loads / stores, address constants, data words); addresses are image addresses"""
import struct, sys
A=sys.argv[1:]; lo,hi=int(A[0],16),int(A[1],16); d=open(A[2] if len(A)>2 else '@BO3@/build/spe/r_draw_depth.bin','rb').read(); W=struct.unpack('>%dI'%(len(d)//4),d); s16=lambda x:(x^0x8000)-0x8000; END=0x15558
R=[]
for i,w in enumerate(W):
    a=4*i; op9=w>>23; t=None; n=''
    if a<END:
        if op9 in (0x61,0x41): t=(w>>7&0xffff)*4&0x3fff0; n={0x61:'lqa',0x41:'stqa'}[op9]                       # absolute
        elif op9 in (0x67,0x47): t=(a+0x4000+s16(w>>7&0xffff)*4)&0x3fff0; n={0x67:'lqr',0x47:'stqr'}[op9]
        elif w>>25==0x21: t=w>>7&0x3ffff; n='ila'
        elif op9 in (0x60,0x62,0x64,0x66,0x40,0x42,0x44,0x46,0x20,0x21,0x22,0x23):
            rel=op9 in (0x64,0x66,0x40,0x42,0x44,0x46); t=((a+0x4000)*rel+s16(w>>7&0xffff)*4)&0x3ffff; n='branch'
        elif op9 in (0x81,): t=s16(w>>7&0xffff)&0x3ffff; n='il'
        elif w>>25 in (0x1c>>1,): pass
    if t is not None and lo<=t-0x4000<hi: R.append(('%x'%a,n,'%x'%(t-0x4000)))
    if 0x4000+lo<=w<0x4000+hi and a>=0: R.append(('%x'%a,'word','%x'%(w-0x4000)))
print(len(R),'references into %x..%x:'%(lo,hi),R[:60])
