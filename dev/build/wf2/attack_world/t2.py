"""all method words that stand as data in the game's depth job (constants of commands), and in the code built with ilhu/iohl (4xxxx)"""
import struct,re
d=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); n=len(d)
W=struct.unpack('>%dI'%(n//4),d[:n//4*4])
import collections
KN={0x1834:'FRONT_FACE',0x1830:'CULL_FACE',0x183c:'CULL_EN',0xa60:'PO_POINT',0xa68:'PO_FILL',0xa6c:'DEPTH_FUNC',0xa70:'DEPTH_WRITE',0xa74:'DEPTH_TEST',0xa78:'PO_FACTOR',0x304:'ALPHA_EN',0x308:'ALPHA_FUNC',0x30c:'ALPHA_REF',0x324:'COLOR_MASK',0x328:'STENCIL_EN',0x348:'STENCIL_EN2',0x32c:'STENCIL_WMASK',0x330:'STENCIL_FUNC',0x33c:'STENCIL_OP',0x1ff0:'ATTR_IN',0x1ff4:'ATTR_OUT',0x1fc0:'VP_TIMEOUT',0x1e94:'VP_MODE',0x1ea0:'VP_START',0x1e9c:'VP_LOAD',0x1efc:'VC_LOAD',0x1d60:'FP_CONTROL',0x8e4:'FP_ADDR',0x142c:'CLIP',0x1454:'FREQ_DIV',0x1738:'BASE_OFFSET',0x173c:'BASE_INDEX',0x1710:'INVAL_VTX_CACHE',0x1714:'INVAL_VTX_FILE',0x1740:'VTX_FORMAT',0x1680:'VTX_OFFSET',0x181c:'IDX_ADDR',0x1820:'IDX_FMT',0x1808:'BEGIN_END',0x1824:'DRAW_INDEX',0x1dac:'RESTART_EN',0x1db0:'RESTART',0xa00:'VIEWPORT_H',0xa04:'VIEWPORT_V',0x394:'CLIP_MIN',0x398:'CLIP_MAX',0xa20:'VIEWPORT_SCALE',0x8c0:'SCISSOR',0x380:'DEPTH_BOUNDS',0x1d7c:'MSAA',0x1828:'POLYMODE',0x182c:'POLYMODE_B',0x384:'DB',0x1e98:'?',0x110:'WAIT_IDLE',0x100:'NOP',0x1ea4:'ZC0',0x1ea8:'ZC1',0x1d84:'ZCULL_EN'}
S=collections.defaultdict(list)
for i,w in enumerate(W):
    c=w>>18&0x7ff; m=w&0xfffc; 
    if (w&3)==0 and (w>>29) in (0,2) and 1<=c<=64 and m in KN and 4*i>=0x15500: S[m].append('%x(%d)'%(4*i,c))
print('data:'); [print('  %4x %-14s %s'%(m,KN[m],' '.join(v[:14]))) for m,v in sorted(S.items())]
# code: ilhu rt,h ; iohl rt,l  -> command words
op=lambda w:w>>23
R={}; C=collections.defaultdict(list)
for i,w in enumerate(W[:0x15500//4]):
    o=w>>23; rt=w&127; im=w>>7&0xffff
    if o==0x105 >>0 and False: pass
    if (w>>23)==0b010000010: R[rt]=(im<<16,i)          # ilhu
    elif (w>>23)==0b010000011: R[rt]=((im<<16|im) if False else im<<16>>0,i) # ilh (approx)
    elif (w>>23)==0b011000001 and rt in R and i-R[rt][1]<60:   # iohl
        v=R[rt][0]|im; c=v>>18&0x7ff; m=v&0xfffc
        if (v&3)==0 and (v>>29) in (0,2) and 1<=c<=64: C[m].append('%x(%d)'%(4*i,c))
print('code:'); [print('  %4x %-14s %s'%(m,KN.get(m,'?'),' '.join(v[:14]))) for m,v in sorted(C.items()) if m<0x2000]
