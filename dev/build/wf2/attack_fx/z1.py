"""z1.py: files (zones) of the snapshot; which file holds the effect_simple programs, the materials with the constant 5daffd11 and the effect definitions; overridden entries"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']
_a=sys.argv; sys.argv=['x']; from snapmem import *; from dump import *; import zones, collections, struct
S=Snap(_a[1] if len(_a)>1 else 'r20c'); ZB=0x1657750
for z in range(33):
    b=S.rd(ZB+80*z,80); w=struct.unpack('>20I',b)
    if w[18] or b[0]: print(z,b[:64].split(b'\0')[0].decode('latin1'),'flags %08x'%w[16],'%08x'%w[17],'state %x'%w[18],'%x'%w[19])
print('current file',S.u32(0x16596a4),'batch',S.u32(0x1578c60-0) if 0 else '')
L=zones.entries(S); print(len(L),'entries'); C=collections.Counter((t,z,bool(o)) for i,t,h,z,f,o in L)
PO={x['pool']:x for x in assets(S)}
for i,t,h,z,f,o in L:
    if t==7 and h in PO and PO[h]['name'].startswith('effect_simple'): x=PO[h]; print('ps',x['name'],'zone',z,'flags',f,'overridden' if o else '','pool %x data %x len %x fl %x nc %x'%(x['pool'],x['data'],x['size'],x['fl'],x['nc']))
print('types with number of entries',sorted(collections.Counter(t for i,t,h,z,f,o in L).items()))
print('materials per zone',{k:v for k,v in C.items() if k[0]==6}); print('effects per zone',{k:v for k,v in C.items() if k[0]==39})
