"""refs.py: every way in which the job program r_draw_lit could reach the function 1f9d0 (whose rest holds our words) or 15570 besides direct branches: data words, immediates (ila, il, ilhu + iohl, ai chains are not followed), absolute branches"""
import struct,sys
B='@BO3@/build/spe/'
for name in ('r_draw_lit.bin','new/r_draw_lit.bin'):
    d=open(B+name,'rb').read(); n=len(d)//4; W=struct.unpack('>%dI'%n,d[:4*n]); print(name,hex(len(d)))
    T={'1f9d0..1fa48':(0x1f9d0,0x1fa48),'15570':(0x15570,0x15574),'1a118':(0x1a118,0x1a11c),'1f9fc':(0x1f9fc,0x1fa00),'11218':(0x11218,0x1121c),'1f8..1fb':(0x1f800,0x1fb00)}
    for k,(lo,hi) in T.items():
        R=[]
        for i,w in enumerate(W):
            a=4*i
            for base,nm in ((0x4000,'LS'),(0,'offset')):
                if lo+base<=w<hi+base: R.append(('word '+nm,hex(a),hex(w)))
                if w>>25==0x21 and lo+base<=(w>>7&0x3ffff)<hi+base: R.append(('ila '+nm,hex(a),hex(w>>7&0x3ffff)))
                if w>>23==0x81 and lo+base<=(w>>7&0xffff)<hi+base: R.append(('il '+nm,hex(a)))
                if w>>23==0xc1 and any((x&0xffff)==(w>>7&0xffff) for x in range(lo+base,hi+base,4)): R.append(('iohl low half '+nm,hex(a)))
            op=w>>23; v=w>>7&0xffff; s=v-(v>>15<<16)
            if op in (0x64,0x66,0x42,0x40,0x46,0x44) and lo<=(a+4*s&0x3ffff)<hi: R.append(('branch',hex(a),hex(a+4*s)))
            if op in (0x60,0x62) and lo+0x4000<=(4*v)&0x3ffff<hi+0x4000: R.append(('absolute branch',hex(a)))
            if op in (0x67,0x61,0x47,0x41) and lo<=(a+4*s&0x3fff0)+15 and (a+4*s&0x3fff0)<hi and k=='1f9d0..1fa48': R.append(('load/store relative',hex(a),hex(a+4*s)))
            if w>>25 in (0x9,0x8) : pass
        print('  ',k,[r for r in R if not (r[0]=='branch' and lo<=int(r[1],16)<hi)][:40])
